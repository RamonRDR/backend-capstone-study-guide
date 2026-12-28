# Senior Mock Interview: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Stage 1: Design a small service from a request

"The loss is clear: two teachers, one room, one time. The empty room is a second problem, and the students are a 'perhaps', so I leave them out and write down why.

My questions are those that change the design. Do lessons begin at any minute, or in fixed blocks? Do they repeat every week? Who may cancel the booking of someone else? What does the school do if the system stops for an hour? Suppose the answers: any time, mostly weekly, only the office, and a printed list on the door.

The names: `room`, `teacher` and `booking`, with a start, an end and a state, `booked` or `cancelled`. The operations: see the bookings of a day, book, cancel. A booking that does not fit gets 409 and says which one is there.

The rule that matters is that two bookings of one room do not overlap. Asking first and writing later has a gap. PostgreSQL has an exclusion constraint for exactly this: same room, ranges of time that overlap, only for the state `booked`. The other way is to lock the row of the room before the check. I choose the constraint, because it also protects from a script written by hand, and I translate its refusal into the 409. The price is an extension, `btree_gist`, and a rule that fewer people know. The end does not belong to the range, so 10 to 11 and 11 to 12 fit.

Weekly lessons are a decision: I would record one booking for each date, created together, in one transaction. Moving one lesson is then easy, and changing the whole term is more work. The hour is the one on the wall of the school, so I keep the time zone and test a change of the clock.

The first slice is one room, one day, book and refuse, with the test of two teachers at once. The office can see it in a week. For the empty rooms, I would first count: a button 'the teacher did not come' for a month, before any automatic release. I leave out the students, payments and messages, each one with a sign to look again."

**Rubric**

- Begins from the loss and separates it from the wishes
- Asks a few questions whose answers change the design, and states assumptions
- Protects the overlap against two simultaneous requests, and compares two ways
- Treats time with care: the limit between two lessons, repetition or time zone
- Ends with a first slice that can be shown and a list of what stays out

## Stage 2: A deployment that went wrong after a migration

"Two things went wrong, and I keep them apart. The first is the order of the delivery: the new index is already in the database, and version 1.0 does not know it. When it breaks the rule, PostgreSQL refuses, and 1.0 has no answer for that, so it gives 500. `/ready` says yes because it looks for tables and columns, and none is missing.

The second is worse: the rule itself. An order with lamps and cables is ordinary work, and the index accepts only one line for each reference. So finishing the delivery does not solve it. The 500 would become a polite 409, and the customer would still go without cables.

In the next ten minutes, I stop the replacement and tell the shops: 'write the second product on paper, the first one is recorded'. Then I put 1.0 back in the copy that has 1.1, and only after that I drop the index. The order matters: 1.1 names the index in its `ON CONFLICT`, and without it every reservation there would fail. With 1.0 everywhere, dropping an index loses no row, and the reservations work as yesterday. I check it with a real order of two products, and not with `/ready`.

The database then says 0005 and the index is not there, so I write that down now. The correction is a new migration, 0006, that accepts both situations. I do not edit 0005, because one database already ran it.

Tomorrow, I ask the client what the rule was for. Probably the same product twice in one order, from two clicks. Then the index has the reference, the product and the warehouse. The old rows are searched before the delivery. And the code that understands the refusal goes out one version before the index. In the review, I look for what let this pass: no example of the rule had an order with two products, and no test ran the old version against the new tables. I would not look for who did it."

**Rubric**

- Explains the 500: the old version meets a rule that it does not know
- Notices that the rule itself is wrong, so going forward does not help
- Puts the old code back before the index leaves, and says that no row is lost
- Tells the shops what to do meanwhile and checks with a real case
- Changes the process, with a new migration and a better order, without blaming a person

## Stage 3: The slow list

"Both proposals may be right, and neither says what is slow. The word that helps me is 'Saturdays'. Something is different on that day: more people, more sales or a job that runs at the same time.

I begin with the log, which has the route and the milliseconds of each request. Is only this list slow, or everything? If everything is slow, the query is not the cause, and I look at the connections, the processor and what else runs on that machine. If only the list is slow, I run `EXPLAIN (ANALYZE, BUFFERS)` on a copy with the real quantity of rows, because a plan on ten products says nothing.

I would look at two suspects. One is requests that wait for a connection, because each copy of the service has a small number of them. The query is then fast, and the request is slow. The other is a sum over reservations that grew, which an index or a smaller page solves.

The cache is my last step and not the first. It would show old quantities on the busiest day, exactly when they matter, so the client would have to accept that. The larger server is honest when the measurement shows a machine that is really full, and it costs money every month.

By the end of the afternoon, I want one number before, one change and one number after, or a clear sentence: 'I do not know yet, and on Saturday this measurement will tell us'. I would also ask how fast is enough. One second may be fine."

**Rubric**

- Uses the difference between the days as the first clue
- Separates a slow query from a request that waits
- Measures with realistic data before choosing
- Gives the price of the cache and of the larger server
- Defines what is fast enough, and what is reported at the end of the afternoon

## Stage 4: A large change and a near date

"I would talk before I write. Forty comments on a screen teach less than half an hour together. I would begin with what is good, something concrete, and then say the goal: 'on Friday I want us both to sleep well after this delivery'.

Then we split it. The renames go into a change of their own, which takes ten minutes to review. The rest is about 700 lines, and I ask for the part with the main rule first. That is where a mistake costs the client money, so that is where I read every line.

For the missing test, I would not write it alone at night. We write it together on Thursday morning: I show how the test holds the row, and they write the case. If it fails, we found the defect two days before the client did.

If it does not fit by Friday, I tell the client on Thursday and not on Friday, with a smaller part that is ready. The date is my responsibility and not the one of the junior. The test of the rule is not what we cut.

And I look at my own part. A change of 1,400 lines means that nobody looked for days. Next time, I ask for a first small change on the second day, and I say it as a rule of the team, not as a punishment for one person."

**Rubric**

- Talks with the person, and begins with something concrete that is good
- Splits the change so that the risky part receives the attention
- Keeps the test of the main rule, and teaches while writing it
- Tells the client early, with something smaller to offer
- Changes the way of working, and takes a part of the responsibility

## Stage 5: Open the service to the outside

"First I ask what they need at home. If it is only to look at the quantities, I can open the reading and leave the sales inside the shop, and that changes the risk a lot.

Before Monday, four things. HTTPS, with a proxy in front of the service, because today a password crosses the network readable. A limit for wrong logins, because outside anybody can try. The practice accounts and the public password cannot exist there, and the service already refuses to start with that password. And the database and the pages of administration stay closed to the outside: only the port of the proxy opens. I would check it from a phone outside the shop, and not only read the configuration.

The next ones may wait some weeks, with a date: a second factor for the managers, alerts when many logins fail, and a way for a person to change the password alone.

A lost phone I treat now, because it will happen: the token ends in one hour, and disabling the person stops it at once. Someone at the shop must know how to do that, or whom to call.

If it does not fit, I say: 'On Monday the sellers can see the quantities at home. Selling from home comes a week later, because today someone could read a password on the way and sell in the name of Ana. If you need the sales on Monday, I can open them for two people, on phones that we prepare.'

She decides what the shop needs. My part is to say the risk in a sentence that she understands, and not to open it in silence."

**Rubric**

- Asks what is needed at home and tries to open less
- Puts encrypted traffic and the limit of guesses before Monday
- Closes everything that does not need to answer outside, and checks from outside
- Separates what can wait, with a date and a reason
- Explains the risk to Marina in her words and offers a smaller step

**Lessons:** [Writing Requirements](../../../../modules/m01/requirements/README.md), [Choosing Between Options](../../../../modules/m02/choosing-between-options/README.md), [Rules in the Database](../../../../modules/m03/rules-in-the-database/README.md), [Indexes with Evidence](../../../../modules/m03/indexes-with-evidence/README.md), [Simultaneous Requests](../../../../modules/m04/simultaneous-requests/README.md), [Basic Security Review](../../../../modules/m05/basic-security-review/README.md), [Going Back a Version](../../../../modules/m07/going-back/README.md), [When to Migrate](../../../../modules/m07/when-to-migrate/README.md), [Diagnosing a Failure](../../../../modules/m08/diagnosing-a-failure/README.md), [Review with a Rubric](../../../../modules/m08/review-with-a-rubric/README.md)

---

[Guide](../../../../README.md) · [Back to the statements](../../../../interviews/mocks/senior/README.md)
