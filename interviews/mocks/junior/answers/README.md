# Junior Mock Interview: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Stage 1: Present a service that you built

"Stockhouse is the stock of a fictional company with two warehouses. Its manager had sold 12 lamps that did not exist, because two sellers looked at the same spreadsheet. So the service has one main promise: what leaves was really available. It is an API in FastAPI with PostgreSQL. It records purchases, sales, transfers and units set aside, and every number can be explained by its history.

The hardest part was the sale by two people at once. My first version passed all the tests, because the tests sent one request at a time. I wrote one that makes two requests meet, saw it fail, and only then corrected it with a lock in the row of the balance.

It does not prove that the service supports many users, because I never measured that, or how I work in a team, because I wrote it alone with a guide. What you can check is the README, the tests, and a page that says what is still missing, such as HTTPS."

**Rubric**

- Begins with the problem of the client, before any technology
- Tells one difficulty as a story: what failed, how it was seen, what changed
- Says at least one thing that the project does not prove
- Is honest about the help received and names something that can be checked
- Ends within three minutes, without visiting every route

## Stage 2: Read a function

"For `NORTH` it answers 90, and that is right. For `EAST` there is no row in the balances, and the sum of no rows in SQL is `NULL` and not 0, so `units` is `None` and the client receives `null`. For `WEST` the result is exactly the same, and this worries me more: an empty warehouse and a typing mistake look equal.

I would do two things. First, look for the warehouse and refuse with `NotFound` when it does not exist, so that the route answers 404. The project already has `warehouse_id` for this. Then I would put `func.coalesce` around the sum, so that an empty warehouse gives 0.

I would write three tests, one for each case, and see the last two fail before the change. I would also ask whether adding lamps and metres of cable makes sense for whoever asked for this number. Perhaps they need one line for each product."

**Rubric**

- Answers 90 for the first case and explains that the sum of no rows is `NULL`
- Notices that an empty warehouse and an unknown code give the same answer
- Refuses the unknown code with 404 and gives 0 for the empty one
- Names one test for each of the three cases
- Reads the code aloud before proposing a change

## Stage 3: Two people sold the last unit

"Both requests read 1 before either of them wrote. Each one was right with what it had read, and both wrote 0. The balance does not even look strange, so the shop discovers it at the shelf. The transaction does not help here: it makes the writes of one request go together, but it does not make another request wait.

I would read the row with `SELECT ... FOR UPDATE`, inside the same transaction. The first request keeps the row until its commit. The second one waits a moment, reads 0 and is refused. The seller sees 'not enough units, 0 available', with the status 409, and can tell the customer something true.

I would not use a lock in Python, because a second copy of the service would not see it. The cost is that sales of the same lamp form a line, so the transaction must be short. And I would write a test that holds the row, sends the second sale and waits until the database says that it is blocked. Sending two requests together and hoping that they meet proves little."

**Rubric**

- Explains the order: both read before either one wrote
- Says why the transaction alone does not prevent it
- Proposes a protection in the database, and not in the memory of one process
- Describes what the second person sees, with a number that helps
- Names a cost of the choice or a way to prove it

## Stage 4: A sentence that is not clear

"The word that I do not understand is 'old'. It may be a product that has been on the shelf for a long time, one that nobody buys, or one that the supplier no longer makes. Each one is a different query, and the last one is not even in the data. So I would begin with: 'tell me about the last time that an old product was a problem'. A real case usually answers three questions at once.

Then I would ask what they would do with the warning: lower the price, send it back, stop buying? And who reads it, and how often? If one person decides once a month, a list is enough, and nobody needs messages every day.

After the call, I would write two or three sentences with one example, such as 'no sale in the last 90 days, with units in some warehouse', and send them back to confirm. I would not start the code while the number 90 is only my guess."

**Rubric**

- Finds the word with more than one meaning and gives at least two readings
- Asks about a real case or about the decision behind the warning
- Uses no technical word in the questions
- Sends back a written example to be confirmed before the code

## Stage 5: Friday, five in the afternoon

"First I would read the failure, because the second run did not explain the first one. I would copy the message to an issue before it disappears. Then I would spend a short time, say twenty minutes, on two questions: does it also fail without my change, if I repeat it several times? And does it depend on time, on order or on two requests that meet?

If it fails on `main` too, my change is not the cause, and I would say so with the evidence, not with 'it passed the second time'. If I cannot tell, I would wait until Monday, since nobody loses anything with this change over a weekend. If someone did need it today, I would explain what I know and what I do not know to the person who decides. I am still learning to judge this, so I would ask for help early and not at seven."

**Rubric**

- Reads and keeps the first failure before anything else
- Checks whether it also happens without the change
- Weighs what is lost by waiting against what is lost by a mistake
- Says clearly what is known and what is not, and asks for help

**Lessons:** [What a Capstone Is](../../../../modules/m00/what-is-a-capstone/README.md), [Asking the Right Questions](../../../../modules/m01/asking-the-right-questions/README.md), [Queries for Real Questions](../../../../modules/m03/queries-for-real-questions/README.md), [Simultaneous Requests](../../../../modules/m04/simultaneous-requests/README.md), [A Test Plan by Risk](../../../../modules/m06/a-test-plan-by-risk/README.md), [The Demonstration](../../../../modules/m08/the-demonstration/README.md)

---

[Guide](../../../../README.md) · [Back to the statements](../../../../interviews/mocks/junior/README.md)
