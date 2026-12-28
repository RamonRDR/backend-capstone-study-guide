# Senior Quiz: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Question 1

**Answer:** B. Only in the list, if Marina accepts an old number, while the sale still reads the locked row.

Showing and deciding are different uses. A list is already old when someone reads it, so 30 seconds may be a fair price, and that is a question for the client. The decision to sell needs the number of now, under the lock. Erasing the memory after a sale reaches only the copy that made it, and the other three keep the old number. The `CHECK` sees the balance and not the units set aside, so it would let promised lamps leave. Before any of this, measure whether the list is what weighs on the database.

**Lessons:** [Simultaneous Requests](../../../modules/m04/simultaneous-requests/README.md), [Choosing Between Options](../../../modules/m02/choosing-between-options/README.md)

## Question 2

**Answer:** False

`NOT VALID` skips only the check of the rows that already exist. From that moment on, every `INSERT` and `UPDATE` must obey the rule, including an `UPDATE` that touches an old wrong row for another reason. This allows a change in steps: first protect what arrives, then repair the old rows calmly, and at last run `VALIDATE CONSTRAINT`, which reads the table without stopping the writes. The warning for the team is that an old row can begin to refuse an edit that worked yesterday.

**Lessons:** [Changing a Table in Use](../../../modules/m03/changing-a-table-in-use/README.md), [Rules in the Database](../../../modules/m03/rules-in-the-database/README.md)

## Question 3

**Answer:** `5`

When the row is free, PostgreSQL reads its newest version, checks the `WHERE` again and calculates with 15, not with the 25 that existed when the statement began. So nothing is lost, and with 5 left a third sale would change no row at all. The answer 15 would be the lost update, which happens when the program reads the number, calculates outside and writes the result. This short form protects one number in one row. When the decision also needs the reservations, a lock before the reads says the same with more freedom.

**Lessons:** [Simultaneous Requests](../../../modules/m04/simultaneous-requests/README.md), [Testing Simultaneous Requests](../../../modules/m06/testing-simultaneous-requests/README.md)

## Question 4

**Answer:** D. Keep the row and its `id`, and replace the `username` with a neutral one, such as `former-7`.

The history keeps a number, and the name lives in one place, so one change removes it from every list. Deleting with everything that points to the row destroys the history, and the balances lose their explanation. With `NULL`, or with one shared user, the name is gone, but nobody can tell the movements of two people apart. Remember the other places: the copies of the database still have the old name until they are thrown away. And whether a neutral name is enough is a question for whoever answers for privacy in the company, not for the code.

**Lessons:** [Recording Who Did It](../../../modules/m05/who-did-it/README.md), [Balance and History](../../../modules/m03/balance-and-history/README.md)

## Question 5

**Answer:** A. How long the locks last, and which requests wait meanwhile.

Five rows prove what the migration does to the data, and say nothing about time. The `ALTER TABLE` that creates the column takes a strong lock, and in the same transaction it is held until the last of the 3 million rows is written, so sales wait. Measure it on a copy with a realistic size. If it takes too long, add the column in one step, fill it in small groups with a commit in each, and only then make it required. The values and the types are what small tests see well, and a single `UPDATE` never stays half done.

**Lessons:** [Testing Migrations](../../../modules/m06/testing-migrations/README.md), [When to Migrate](../../../modules/m07/when-to-migrate/README.md)

## Question 6

**Answer:** C. That the image which was published starts, because nobody ever ran that one.

The hashes prove the packages, and the commit proves the code. But the second build is another object: files receive other times, so its digest is normally different, and a full disk or a changed step of that job would reach only the shop. The chance is small, and closing it is cheap: publish the image that was tested, identified by its digest, or start the exact image that will be published. The `release.yml` of Stockhouse does the second: it starts the image that it is going to publish, before the push.

**Lessons:** [From Commit to Version](../../../modules/m07/from-commit-to-version/README.md), [An Image for Stockhouse](../../../modules/m07/an-image-for-stockhouse/README.md)

## Question 7

**Answer:** B. Write the message in a table with the sale, and let another process send it until it works.

The sale and its message enter in one transaction, so there is no sale without a message waiting. The sender may stop between sending and marking it as sent, and then it sends again: the number makes the repetition harmless. Inside the transaction, the lamps stay locked during the call, and an undone sale cannot take back a message that already left. After the commit, or in a thread, a process that stops at the wrong moment forgets the message, and nothing remembers that it was missing. The price is one more process, a small delay, and someone who watches the messages that never leave.

**Lessons:** [Transfers and Transactions](../../../modules/m04/transfers-and-transactions/README.md), [Safe Retries](../../../modules/m04/safe-retries/README.md)

## Question 8

**Answer:** D. Count by account and by origin in a shared place, with waits that grow and end.

One count for the three copies is the real count. Looking at the account and at the origin sees both one person who tries many passwords and one place that tries many names, and a wait that ends does not become a weapon. An account that closes until a manager acts can be closed by anyone who knows the name `ana`. A memory for each copy gives three times the attempts and forgets everything at a restart. A login of five seconds punishes everybody, and a few guesses together take the processor of the whole service. A second factor would come next, for the managers first.

**Lessons:** [Basic Security Review](../../../modules/m05/basic-security-review/README.md)

## Question 9

**Answer:** C. A copy every 30 minutes on another machine, and a restore that was rehearsed and timed.

Her sentence has two limits: how much work may be lost, and, behind it, how long the shop can wait. Copies every 30 minutes lose at most about half an hour, another machine survives the broken one, and the timed rehearsal says when the shop returns. A nightly copy loses the whole morning. A copy on the same disk breaks with it, and an alert does not change that. The second server helps when a machine stops, but it also repeats a wrong `DELETE` at once, so it does not replace the copies. Show Marina the measured time, because she may answer that it is too long.

**Lessons:** [Writing Requirements](../../../modules/m01/requirements/README.md), [Documentation for the Next Person](../../../modules/m08/documentation-for-the-next-person/README.md)

## Question 10

**Answer:** `6`

PostgreSQL takes the next number before it discovers the conflict, and a number that was taken never comes back, not even when the transaction is undone. The two refused rows spent 4 and 5. Giving the numbers back would force every insert to wait for the previous transaction to end. So an `id` identifies a row and says nothing else: it does not count the products, a gap is not a deleted row, and it cannot serve as the number of an invoice that must have no gaps.

**Lessons:** [From Domain to Tables](../../../modules/m03/from-domain-to-tables/README.md), [The First Complete Slice](../../../modules/m04/first-complete-slice/README.md)

## Question 11

**Answer:** B. A refused transfer may keep the half that was written, because no exception undoes it.

In Stockhouse, an exception that crosses the transaction is what undoes everything. Here it stops inside, and the transaction commits. A transfer of 10 lamps from South, which has none, to North writes North first, because the order is alphabetical, and then South refuses: North ends with 10 lamps from nowhere. There is a second effect: after a new purchase, a repetition with the same key would still receive the old refusal. The table does grow, but that is only a cost. The unique key still makes the second request wait, and the locks end at the commit.

**Lessons:** [Safe Retries](../../../modules/m04/safe-retries/README.md), [Transfers and Transactions](../../../modules/m04/transfers-and-transactions/README.md)

## Question 12

**Answer:** A. The version that each copy says in `GET /health`, asked one by one.

One in three, with three copies, points to one copy that is different, and an operation that does not exist there gives exactly a 404. Asking each copy directly confirms it in seconds: one of them probably still says 1.0. The three share one database, so a wrong migration would fail in all of them. A slow plan gives a slow answer, not a 404. And an old copy is ready too, because its tables are there, so `/ready` says yes every time. Then look at why that copy stayed behind, or the next delivery will repeat it.

**Lessons:** [Diagnosing a Failure](../../../modules/m08/diagnosing-a-failure/README.md), [Running the First Milestone](../../../modules/m00/running-the-first-milestone/README.md)

---

[Guide](../../../README.md) · [Back to the statements](../../../quizzes/senior/README.md)
