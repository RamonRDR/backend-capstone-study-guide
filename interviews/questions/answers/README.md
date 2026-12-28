# Technical Interview Questions: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Question 1

**A rule of the business can live in the code or in a constraint of the database. How do you decide?**

I ask two things: does the rule need information from more than one row, and what happens if some path forgets it? In a stock service, "the code of a product never repeats" fits in a unique constraint. The database sees every insert, also the one of a script or of two requests together, so I trust it more than a search before the insert. "Sell only what is available" needs the balance and the open reservations, so I write it in the code, inside a transaction, where I can test it without a database.

Often I use both. The code gives a clear refusal with the available quantity, and a check that the balance is never negative stays below it for the day when the code has a defect. The cost is a rule in two places, which must change together. It depends on who writes in the database: the more programs do it, the more I want the rule there.

**Rubric**

- Gives one rule that fits in a constraint and one that does not, with the reason
- Says that a search before the insert fails with two requests together
- Uses the database as the last protection, and the code for a clear refusal
- Names the cost of having the rule in two places

**Lessons:** [Rules in the Database](../../../modules/m03/rules-in-the-database/README.md), [Business Rules in One Place](../../../modules/m04/business-rules-in-one-place/README.md)

## Question 2

**When does an API answer 401, when 403 and when 404? Give an example of each one.**

I think about what the client can do next. 401 means "I do not know who you are": the token is missing, wrong or expired, and logging in helps. 403 means "I know who you are, and you may not do this". For example, a seller tries to correct the stock, and only a manager may. Logging in again changes nothing. 404 means that the thing is not there, such as a product code that nobody recorded.

I check in this order: first who is calling, then the permission, then the thing. So someone without a token always receives 401, and does not discover which codes exist. There is a case that depends: when even the existence is private, such as the order of another customer, I prefer 404 in place of 403, because 403 confirms that the order exists. In a shop where every seller sees every product, that would only make the errors harder to understand.

**Rubric**

- Links each status to what the client can do next
- Separates who is calling from what this person may do
- Says the order of the checks and what it avoids revealing
- Knows a case in which 404 is used in place of 403, and when it is not worth it

**Lessons:** [Permission on Each Operation](../../../modules/m05/permission-on-each-operation/README.md), [One Error Format](../../../modules/m02/one-error-format/README.md)

## Question 3

**A service has `/health` and `/ready`. Why are there two, and what would go wrong with only one?**

They answer different questions. `/health` says that the process is alive, and it does not ask anyone else. `/ready` says that the service can do its work now, so in my project it asks the database whether the tables that this version uses are there.

The difference matters because the reaction is different. When a process is not alive, restarting it helps. When it is alive and not ready, a restart usually does not help: the problem is the database or a migration, and what makes sense is to stop sending requests and look there. If I had only `/health` and it asked the database, a stop of one minute could make a tool restart every healthy copy of the service. If I had only the simple one, requests would arrive at a service that can only answer 503.

What `/ready` should check depends on the service. I put in it only what no request can live without, and I keep it cheap, because it is asked all the time.

**Rubric**

- Defines the two states with one sentence for each
- Says that the reaction is different: restart, or stop sending requests
- Explains the harm of a health check that asks the database
- Chooses what the ready check asks, and keeps it cheap

**Lessons:** [Running the First Milestone](../../../modules/m00/running-the-first-milestone/README.md), [Everything with One Command](../../../modules/m07/everything-with-one-command/README.md), [Diagnosing a Failure](../../../modules/m08/diagnosing-a-failure/README.md)

## Question 4

**The tests could use a real PostgreSQL, a lighter database in memory or a substitute written by you. What would you choose?**

I start from what the test must prove. A rule such as "a sale takes at most what is available" is a function that receives numbers, so its tests need no database at all, and they run in milliseconds.

When the behavior depends on the database, I use the same one that runs in the shop. In my project the important promises are of this kind: a constraint refuses a repeated code, a row lock makes the second sale wait, a migration keeps the old rows. A substitute would only repeat what I believe about PostgreSQL, and a lighter database has other types and other locks. The tests could pass there while the real service sells the same lamp twice.

The price is a server that must be running and a slower suite. I pay less by creating the tables once and emptying them before each test. If the code used only simple queries, or if the other side was a payment company, a substitute would make sense, with a few tests against the real thing.

**Rubric**

- Separates the rules that need no database from the behavior that does
- Names something that only the real database shows, such as a lock or a constraint
- Admits the price and says how to reduce it
- Gives a case in which a substitute is the good choice

**Lessons:** [Testing with PostgreSQL](../../../modules/m06/testing-with-postgresql/README.md), [Testing the Rules](../../../modules/m06/testing-the-rules/README.md), [A Test Plan by Risk](../../../modules/m06/a-test-plan-by-risk/README.md)

## Question 5

**What does a transaction guarantee, and what does it not guarantee? Use an operation that changes two tables.**

A transaction makes several changes count as one. When a seller records a sale, my service lowers the balance and adds a line to the history. If the power goes out between the two, or if a rule refuses the second one, the database keeps neither. Nobody sees a balance without its explanation, and after the commit both stay, also when the server restarts.

It does not guarantee that my decision was right. In the default level of PostgreSQL, two transactions can both read 25 units, both decide that 20 may leave, and both write. Each one is complete, and the stock is wrong. For that I need a lock on the row before I read it, or a check at the moment of writing.

It also does not reach outside the database. An email that was already sent does not come back when the transaction is undone. So I keep the transaction short, only with what must change together, and I do the rest after the commit.

**Rubric**

- Explains all or nothing with two concrete changes
- Says that two complete transactions can still give a wrong result together
- Names a protection for that case, such as a lock
- Knows that an effect outside the database is not undone

**Lessons:** [Transfers and Transactions](../../../modules/m04/transfers-and-transactions/README.md), [Recording Movements](../../../modules/m04/recording-movements/README.md)

## Question 6

**Why use migrations, if someone can run an `ALTER TABLE` by hand in the database?**

The command by hand changes one database, on one day, and leaves the knowledge with one person. A migration is the same change written in a numbered file, in the repository. My machine, the pipeline and the shop run the same steps in the same order, and each database remembers in which step it is. The review of the code also sees the change of the table.

The part that I value most is the test. I can create the tables of the old version, put rows in them, run the migration and check that nothing was lost. A required column without a value only fails when there are rows.

I never edit a migration that another database already ran, because it would not run again there: I write a new one. I also read what the tool generated, because when I change a name, it believes that one column disappeared and a new one was born. In an emergency a command by hand may be necessary, and then I write the migration that says the same.

**Rubric**

- Says that every database receives the same steps in the same order
- Mentions the review or the history of the change
- Tests with rows that already exist, and not only with an empty database
- Never edits a migration that already ran in another place

**Lessons:** [The First Migration](../../../modules/m03/first-migration/README.md), [Testing Migrations](../../../modules/m06/testing-migrations/README.md), [Seed Data](../../../modules/m03/seed-data/README.md)

## Question 7

**How should a service keep the passwords of its users, and why is encrypting them not a good answer?**

The service should not be able to read them. Encryption can be undone by whoever has the key, so one stolen server gives every password. I keep a hash, which goes in one direction, made by a function that is slow on purpose, such as scrypt, Argon2 or bcrypt. A fast function like SHA-256 would let someone with a copy of the table try a very large number of guesses each second.

Each password also receives its own salt, a random value kept beside the hash. Two people with the same password then have different rows, and a table of ready answers is useless. At the login I calculate again with the same salt and compare.

The rest matters as much. The password never enters a log or an error, and a wrong name and a wrong password receive the same answer. The slow function costs memory and time in my own service too, so I measure it. If the company already has an identity provider, I would rather not keep passwords at all.

**Rubric**

- Explains one direction, in contrast with something that a key can undo
- Asks for a slow function and says against what
- Says what the salt solves
- Keeps the password out of logs and errors, or prefers not to keep it at all

**Lessons:** [Adding Login to the Service](../../../modules/m05/adding-login/README.md), [Secrets of the Service](../../../modules/m05/secrets-of-the-service/README.md)

## Question 8

**All the tests of a project pass. What does that prove, and how do you find out whether they are good tests?**

It proves only that the code does what those tests ask, in the cases that someone remembered. An empty suite also passes. So I ask another question: if the code were wrong, would someone notice?

The simplest way to know is to see the test fail. When I repair a defect, I write the test first and run it while the defect is still there. For a suite that already exists, I choose a rule that would cost money, break it on purpose, and run the tests. In my project I took the lock out of the sale, and the common tests stayed green, because they send one request at a time. A test with two requests was missing.

I also read what each test compares. "The status is 200" says little if the balance in the database is wrong. Coverage helps me find code that nobody runs, but it counts a line even when no test looks at its result. How far to go depends on the risk: I do not break every line, only what would hurt.

**Rubric**

- Says that green means only the cases that someone wrote
- Sees the test fail, or breaks the code on purpose
- Checks the result, such as the balance, and not only the status
- Gives coverage its real value and chooses by risk

**Lessons:** [Judging the Suite](../../../modules/m06/judging-the-suite/README.md), [Your Working Rhythm](../../../modules/m00/working-rhythm/README.md)

## Question 9

**Compare a lock on the row with an optimistic check, such as a version number. When do you use each one?**

With a lock, I read the row with `FOR UPDATE`, and whoever comes later waits until my transaction ends. With an optimistic check, nobody waits: I read the row and its version, and I write only if the version is still the same. If not, someone changed it first, and I must decide again.

I choose by two things: how often two people want the same row, and how long the decision takes. In a sale, the decision takes milliseconds, and at a busy hour many tills want the same product. A short lock is simple there: each one waits and then sees the true number. With the optimistic check, many would fail and try again.

When a person opens a form and saves it ten minutes later, a lock would be terrible, because a connection and a row would wait for a human. There I use the version, and I show "someone changed this, look again". In both cases I test with an order that I control, and the locks of several rows always follow the same order.

**Rubric**

- Says who waits and who tries again in each one
- Decides by how often people collide and by how long the decision takes
- Never holds a lock while a person thinks
- Mentions the order of the locks or a test of the simultaneous case

**Lessons:** [Simultaneous Requests](../../../modules/m04/simultaneous-requests/README.md), [Testing Simultaneous Requests](../../../modules/m06/testing-simultaneous-requests/README.md)

## Question 10

**A client may send the same request twice. When is a unique constraint enough, and when do you need an idempotency key?**

I ask whether two equal requests can both be real. Two products with the same code cannot, so a unique constraint stops the second one. The client receives a 409, reads that the product exists, and nothing was duplicated.

Two sales of 10 lamps can both be real: two customers wanted the same thing. Only the client knows that it is repeating, so it sends an `Idempotency-Key`, a new one for each intention and the same one in each repetition. I save the key, the request and the answer in the same transaction as the sale. The repetition receives the first answer, and not an error, which is the other advantage over the constraint. The same key with another body is refused.

The key is also protected by a unique constraint, so one is built on top of the other. The cost is a table that grows and a decision about how long to keep it. If the client already has a natural number, such as an order line, I would use that with a constraint.

**Rubric**

- Asks whether two equal requests can both be real
- Saves the key in the same transaction as the change
- Compares what the client receives the second time in each solution
- Refuses the same key with another body, or says how long the key is kept

**Lessons:** [Safe Retries](../../../modules/m04/safe-retries/README.md), [Rules in the Database](../../../modules/m03/rules-in-the-database/README.md)

## Question 11

**A list grows every day. Compare pages by number, with `OFFSET`, and pages that continue from the last item. Which one do you choose?**

With `OFFSET`, the client asks for page 5, and the database reads and throws away everything before it. A page far from the start costs more, and when a new line enters at the top, every line moves one place, so the client sees the last item of a page again at the beginning of the next one.

In the other way, called keyset, the client sends the last item that it saw, and the query asks for what comes after it: `WHERE id < 120 ORDER BY id DESC LIMIT 50`. With an index on that column, a far page costs almost the same as the first one, and new lines do not move anything. The order needs a unique column, or two lines with the same value could be lost between pages.

I lose the jump to page 37 and the total of pages. For the history of a stock I choose keyset, because people go back in time step by step. For a small administrative table that rarely changes, page numbers are fine and simpler.

**Rubric**

- Explains a repeated or lost line when the list changes between pages
- Explains why a page far from the start costs more with an offset
- Asks for an order without ties, and an index for it
- Says what is lost and when page numbers are good enough

**Lessons:** [Lists and Reports](../../../modules/m04/lists-and-reports/README.md), [Indexes with Evidence](../../../modules/m03/indexes-with-evidence/README.md)

## Question 12

**A report that took one second now takes twenty. Walk me through what you do before you create an index.**

First I check that the query is really the slow part, and that it is slow every time. The log has the duration of each request, so I can see when it began and whether other routes became slow too. If everything is slow, or if it is slow only at some hours, I look for a lock or a busy machine before I look at the query.

Then I run the query with `EXPLAIN (ANALYZE, BUFFERS)`, in a copy with as many rows as the real one, because with ten rows the plan is another. I look for the step that reads far more lines than it returns. Often the repair is in the query: it reads two years to show one month.

If one selective condition reads the whole table, I create the index in the copy, measure again and keep the two plans in the pull request. An index takes space, and every insert pays for it. If the report runs once a month, twenty seconds may even be acceptable, and I would ask.

**Rubric**

- Confirms with evidence which part is slow, and since when
- Reads a real plan with a realistic number of rows
- Considers a lock or a change in the query before the index
- Measures again and names what the index costs

**Lessons:** [Indexes with Evidence](../../../modules/m03/indexes-with-evidence/README.md), [Diagnosing a Failure](../../../modules/m08/diagnosing-a-failure/README.md)

## Question 13

**How do you know whether a change in an API breaks its clients, and how do you deliver one that does?**

I imagine a client that was written last month and will not change. What it sends today must still be accepted, and what it reads today must still be there, with the same meaning. So a new optional field or a new operation is compatible. Removing or renaming a field, making a field required or lowering a limit is not.

A tool can compare the old contract with the new one in the pipeline. But it compares the shape. If `expires_in` changes from seconds to minutes, the type is the same and every client breaks in silence. For the meaning I need a person who reads the difference.

When I must break something, I first ask whether I can add in place of changing: a new field beside the old one. If not, the new behavior goes to a new address, such as `/v2`, and the old one continues with a date for its end, and I measure who still uses it. With a single client in the same repository, I would simply change both together.

**Rubric**

- Reasons from an old client that will not change
- Gives one compatible change and one that breaks
- Says that a change of meaning escapes a tool
- Has a way to deliver it: add beside, a new version, a date and a measure of the use

**Lessons:** [Contract and Compatibility](../../../modules/m02/contract-and-compatibility/README.md), [Testing the Contract](../../../modules/m06/testing-the-contract/README.md)

## Question 14

**What do you write in the log of a backend service, and what do you never write there?**

I start from the question that someone will ask: "it failed for me at ten o'clock, why?". For that I want one line for each request, in a format that a program can read, with the time, the method, the route, the status, the duration and a number that identifies the request. The client receives the same number, so a complaint leads to one line. When something fails inside, a second line has the kind of error and the place, with the same number.

I never write passwords, tokens, the body of a request or a header of authorization. I also avoid names, emails and the address with its values, because a search or a code may be personal. I write the pattern of the route and the number of the user.

There is a price: some questions have no answer in the log, such as which product was refused. I add a field when a real question needs it. And 409 is not an error for me, or soon nobody looks at the errors.

**Rubric**

- Starts from the questions that the log must answer
- Uses a number of the request that the client also receives
- Leaves out secrets and personal data, also in the address
- Admits what the log cannot answer, or separates refusals from errors

**Lessons:** [Logs That Answer Questions](../../../modules/m08/logs-that-answer-questions/README.md), [Secrets of the Service](../../../modules/m05/secrets-of-the-service/README.md)

## Question 15

**The same image runs on your machine and in the shop. How do you handle what is different, and what happens when someone forgets a setting?**

The image has the code and nothing about the place. What changes, such as the address of the database, comes from outside when the container starts. So what I tested is exactly what I deliver, and no password is inside something that is copied to a registry.

I read all the settings in one place, at the start, and I check them there. If the address is missing or has a wrong format, the service stops with a message that names the variable and never shows its value.

The default deserves care, because it is what happens when someone forgets. In my project the strict side is the default: the public password of practice works only when someone writes that this is the practice environment. If the shop forgets the setting, it stays protected and refuses to start. The opposite default would open the shop in silence.

For the secret I prefer a file or a secret manager to a variable, because variables appear in more places. That depends on the platform.

**Rubric**

- Keeps one image, and brings from outside what changes
- Checks at the start, and names the variable without its value
- Chooses the default by what happens when someone forgets
- Keeps the secret out of the image and says where it lives

**Lessons:** [Configuration per Environment](../../../modules/m07/configuration-per-environment/README.md), [An Image for Stockhouse](../../../modules/m07/an-image-for-stockhouse/README.md), [Secrets of the Service](../../../modules/m05/secrets-of-the-service/README.md)

## Question 16

**What do you gain by separating routes, rules and access to the database, and when is this separation too much?**

I gain a place for each kind of change. The route knows HTTP: it reads the request and gives the answer. The rule knows the business and receives plain values, so I test "units set aside cannot be sold" in milliseconds, without a server. The part of the database knows the transaction and the locks. When a second door appears, such as a command or an import, it calls the same function, and the rule is not copied.

What makes it real is a direction: the rules import neither the web framework nor the database. I check that with a small test that reads the imports, because a folder with a nice name does not stop anyone.

It is too much when a layer only repeats the one below. In my project a simple query has no rule, so the route calls the function that reads, and nothing else is in the middle. For a script of fifty lines I would separate nothing. I add a layer when it takes away a real pain, and I write down why.

**Rubric**

- Says what each part knows, with an example
- Links the separation to a concrete gain, such as a fast test or a second door
- Names the direction of the dependencies and a way to check it
- Recognizes a layer that only repeats another one

**Lessons:** [Layers and Dependencies](../../../modules/m02/layers-and-dependencies/README.md), [Business Rules in One Place](../../../modules/m04/business-rules-in-one-place/README.md), [Choosing Between Options](../../../modules/m02/choosing-between-options/README.md)

## Question 17

**A new version has a defect in production. How do you decide between going back and going forward with a fix?**

First I ask what it costs right now, and to whom. If people cannot sell, I want the fastest safe step, and I look for the cause later. Going back to the previous image is usually that step, because it was already tested and running yesterday.

The question that decides is the data. The old version must be able to read what the new one wrote. If the release only added a nullable column, the old code ignores it. If it already wrote rows with a state that the old code does not know, going back changes one defect for another. Undoing the migration is the last option, since it can delete what customers did after the release.

So I go forward when the way back is closed, when the defect is small, or when the cause is clear and the fix is one line with a test.

What I really want is to decide this before the release: each migration works with two versions, new values are read before anyone writes them, and the way back was rehearsed.

**Rubric**

- Begins with the harm now, and separates stopping it from finding the cause
- Asks whether the old version can read what the new one wrote
- Treats undoing the migration as a possible loss of data
- Prepares the way back before the release

**Lessons:** [Going Back a Version](../../../modules/m07/going-back/README.md), [Changing a Table in Use](../../../modules/m03/changing-a-table-in-use/README.md), [From Commit to Version](../../../modules/m07/from-commit-to-version/README.md)

## Question 18

**Someone proposes a queue between the API and the stock, "so that it scales". How do you evaluate it?**

I ask which problem we have today. With a synchronous call, the seller knows in the same second whether the sale was accepted, and one transaction protects the balance. That answer is a requirement here: the customer is at the counter. With a queue, the API can only say "received", and the refusal comes later, when the customer has already left.

The queue also brings work that nobody sees in the diagram: messages that arrive twice or out of order, a consumer that stopped, a place for the ones that always fail, and a new thing to watch.

I would use it for what does not need an answer now: sending an email, updating a report, telling another system. There it protects the sale from someone else's failure, and I would record the message in the same transaction as the sale, so that neither exists without the other.

Before deciding, I would measure how many sales per second we have and how many one server supports. If the number is near, I reopen the discussion.

**Rubric**

- Asks for the present problem and a number before the solution
- Says what the person loses when the answer comes later
- Lists the new failures: repeated, out of order, stopped, always failing
- Finds a place where the queue is the good choice

**Lessons:** [Choosing Between Options](../../../modules/m02/choosing-between-options/README.md), [Transfers and Transactions](../../../modules/m04/transfers-and-transactions/README.md), [Scope and Non-goals](../../../modules/m01/scope-and-non-goals/README.md)

## Question 19

**How do you decide what stays out of the first version of a product, and how do you defend that decision?**

I begin with the loss that made someone call us. In a stock project, two sellers had sold the same boxes, so the first version had to refuse a sale beyond the stock. Everything else is compared with that: if this is missing on the first day, does the loss continue?

Some things look optional and are not. A history of each change was not requested, but without it nobody could explain a wrong number, and it cannot be added for the past. I keep in what is expensive or impossible to add later, and I take out what can be added without changing the rest.

I defend it in writing, with three columns: what is out, why, and which sign makes us look again. I also say what people do in the meantime, because "later" without a way to work today is only a problem that I passed to them. If the client says that I am wrong about the order, I change the order, not the date in silence.

**Rubric**

- Compares each item with the main loss of the client
- Keeps in what cannot be added later, even if nobody asked for it
- Writes the reason and the sign to look again
- Says what people do in the meantime, and accepts that the client changes the order

**Lessons:** [Scope and Non-goals](../../../modules/m01/scope-and-non-goals/README.md), [Vertical Slices](../../../modules/m01/vertical-slices/README.md), [Estimating and Replanning](../../../modules/m01/estimating-and-replanning/README.md), [Closing Version 1.0.0](../../../modules/m08/closing-version-one/README.md)

## Question 20

**A small service starts to receive real users, and you may create only three alerts. Which ones do you choose?**

An alert interrupts a person, so I accept one only when somebody is being harmed and whoever receives it can do something now. I start from what the seller feels.

The first: a sale is failing. I count the 5xx answers in the routes that write, as a part of all requests, during five minutes. A 409 is a rule that worked, so it stays out.

The second: the service does not answer from outside. The log cannot tell me that, because a service that stopped writes nothing.

The third is about the data: once a day, a query compares each balance with the sum of its movements. A difference means that something wrote outside the path that we know.

I refuse "the processor is at 80%". It helps in a diagnosis, on a page that I open, but alone it does not say that anyone lost something. The limits depend on the hours of the shop and on who answers. After a month I look again: an alert that nobody acted on is changed or removed.

**Rubric**

- Accepts an alert only when someone is harmed and a person can act now
- Watches the service from outside, because a stopped service writes no log
- Separates a rule that refuses from a failure
- Refuses an alert about the machine alone, and reviews the ones that exist

**Lessons:** [Logs That Answer Questions](../../../modules/m08/logs-that-answer-questions/README.md), [Diagnosing a Failure](../../../modules/m08/diagnosing-a-failure/README.md), [Balance and History](../../../modules/m03/balance-and-history/README.md)

## Question 21

**The page of balances is slow at busy hours, and someone wants a cache in front of it. What do you ask before you say yes?**

My first question is why it is slow, because a cache hides the cause. At busy hours I suspect a wait and not a calculation: a lock, or no free connection. I look at the duration in the logs and at what the database is waiting for. If one query reads too many rows, a better query or an index solves it.

The second question is how old the number may be. For a page that helps to decide what to buy, one minute is fine. For the sale it is not: the decision must read the real row. So a cache never enters the path that writes.

The third is who removes the old value. A short time to live is simple, with a small error. Deleting the entry at each sale looks exact, and it fails when the service stops between the commit and the deletion.

If we measured, the query is already good and the page can be one minute old, I say yes, with that limit written down and a way to turn it off.

**Rubric**

- Looks for the cause with a measurement before accepting
- Asks how old the number may be, for each use
- Keeps the cache out of the decision that writes
- Says how the old value leaves, and what can go wrong

**Lessons:** [Balance and History](../../../modules/m03/balance-and-history/README.md), [Indexes with Evidence](../../../modules/m03/indexes-with-evidence/README.md), [Choosing Between Options](../../../modules/m02/choosing-between-options/README.md)

## Question 22

**A test fails once in every twenty runs, and the team runs the pipeline again until it is green. What do you do?**

I treat it as information. Either the test depends on something that it does not control, or the service has a defect that appears only in some order. Repeating until it is green teaches everyone to ignore it.

First I make it fail on purpose: I run only that test many times, then with its neighbors. Then I look for what decides the result. The usual suspects are data left by another test, a pause that guesses a time, a date near midnight, or two requests that sometimes meet.

In my project, a test of twenty deliveries caught a missing lock only when the threads met. The repair was to let the test decide the order: it holds the row, waits until the database says that someone is blocked, and only then continues.

If I cannot repair it today, I take it out of the way of the others with an issue, an owner and a date, and I say which risk is without a test until then. Deleting it, or adding automatic repetitions, only hides the question.

**Rubric**

- Considers that the defect may be in the service and not in the test
- Reproduces the failure and looks for what decides the result
- Makes the test control the order, the data or the time
- Has a plan for today that does not hide the risk

**Lessons:** [Testing Simultaneous Requests](../../../modules/m06/testing-simultaneous-requests/README.md), [Judging the Suite](../../../modules/m06/judging-the-suite/README.md), [The Project Pipeline](../../../modules/m07/the-project-pipeline/README.md)

## Question 23

**A security review of a small service gives you fifteen findings, and you have one week. How do you order them?**

I rewrite each finding as a sentence with a person in it: who could do what, and what we would lose. Several usually become one, such as four routes without a login.

Then I order by three things: the damage, how easy it is, and who can reach it today. An operation open to anyone on the network goes first, before a perfect password policy. The place counts as much as the defect. Traffic without encryption can wait while the service answers only on my machine, and it becomes the first item on the day before it leaves.

I also look at what one change solves. Asking for a login on the whole router closes the open ones and the one that someone will add next month. I add a test that tries each operation, so the finding does not come back.

At the end of the week some items stay open. I write them with what happens today and before which event they must be solved, and someone in the business accepts that with me.

**Rubric**

- Turns each finding into a person, an action and a loss
- Orders by damage, ease and who reaches it today
- Prefers a change that closes a whole class, with a test
- Writes what stays open, until when, and who accepts it

**Lessons:** [Basic Security Review](../../../modules/m05/basic-security-review/README.md), [Who May Do What](../../../modules/m05/who-may-do-what/README.md), [Review with a Rubric](../../../modules/m08/review-with-a-rubric/README.md)

## Question 24

**When would you split one service into two, and what do you lose on the day you do it?**

I would split for a reason that I can name: two teams that block each other's deliveries, a part with a very different load, or a part that must continue when the other one stops. "The code is a mess" is not one of them, because the mess would have a network in the middle.

What I lose first is the transaction. Today a delivered reservation and its sale change together. With reservations in one service and the stock in another, one can work and the other fail, and I must write what happens then: repeat safely or compensate. I also lose the simple query that joins two tables, and I gain two deliveries and a contract between them.

So the first step is inside the same service: clear modules, a direction for the imports, and no module that reads the tables of the other. If that border stays quiet, cutting there is cheap.

For a shop with two warehouses and one team, I would stay with one service, and I would write down what would make me look again.

**Rubric**

- Gives a concrete reason to split, and refuses a weak one
- Names the transaction as the first loss, with an example
- Tries the border inside one service first
- Decides for the case at hand and says what would reopen it

**Lessons:** [Layers and Dependencies](../../../modules/m02/layers-and-dependencies/README.md), [Naming the Domain](../../../modules/m02/naming-the-domain/README.md), [Decision Records](../../../modules/m02/decision-records/README.md), [Transfers and Transactions](../../../modules/m04/transfers-and-transactions/README.md)

---

[Guide](../../../README.md) · [Back to the statements](../../../interviews/questions/README.md)
