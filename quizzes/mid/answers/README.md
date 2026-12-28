# Mid-level Quiz: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Question 1

**Answer:** `0`

The `LEFT JOIN` keeps the 7 movements, with an empty `username`. Then the `WHERE` compares that `NULL` with a name, the result is unknown, and a line enters only when the condition is true. The report says that nothing exists, and no error warns anyone. If the unknown ones must count, write `u.username IS DISTINCT FROM 'marina'`, which gives 7. Before that, ask whether "nobody knows who" is the same as "not marina" for whoever reads the report.

**Lessons:** [Queries for Real Questions](../../../modules/m03/queries-for-real-questions/README.md), [Recording Who Did It](../../../modules/m05/who-did-it/README.md)

## Question 2

**Answer:** D. A sale takes units that someone set aside while it was waiting for the lock of the balance.

The sale counts the reservations, stops at the lock, and meanwhile someone sets 20 lamps aside and commits. The sale continues with the new balance and the old count. In the default level, each statement sees what was committed when it started, so being in one transaction does not freeze the two reads. The balance itself is still safe, because it is read with the lock, so two sales never share one number. And there is no deadlock with only one lock for each sale. The rule: first lock, then read everything that the decision uses.

**Lessons:** [Simultaneous Requests](../../../modules/m04/simultaneous-requests/README.md)

## Question 3

**Answer:** True

In PostgreSQL, `CREATE TABLE` belongs to the transaction like any `INSERT`, and `env.py` runs the migrations inside one transaction, together with the number of the version. Everything enters or nothing does, so you correct the file and run it again. Not every database does this, and some commands of PostgreSQL, such as `CREATE INDEX CONCURRENTLY`, refuse to run inside a transaction. A migration that uses them needs its own plan for a failure in the middle.

**Lessons:** [When to Migrate](../../../modules/m07/when-to-migrate/README.md), [Testing Migrations](../../../modules/m06/testing-migrations/README.md)

## Question 4

**Answer:** B. 422, because the key belongs to a request that another person made.

The table has one row for each key, whoever sent it, and the service compares the saved request with the new one. The person is part of it, so the two are different and the answer is `key-reused`. Giving the answer of ana to marina would hide a second sale, or show someone a result that belongs to another person. Separate keys for each person would be a possible design, but then the person would have to be part of the primary key. The 409 is for the state of the stock, and here the service refuses before it looks at the stock.

**Lessons:** [Safe Retries](../../../modules/m04/safe-retries/README.md), [Recording Who Did It](../../../modules/m05/who-did-it/README.md)

## Question 5

**Answer:** C. In a rule that receives the person and the author read with the reservation.

The answer depends on a row: who created this reservation. So the function reads the reservation with its lock and `created_by`, and a rule without HTTP decides with the two people and the role. The declaration of the route runs before anyone reads the row, so it can only decide what depends on the role alone. A name in the body is what the client says about itself, and anyone can write another one. A hidden button is a kindness of the screen, and the request can be sent without it.

**Lessons:** [Permission on Each Operation](../../../modules/m05/permission-on-each-operation/README.md), [Who May Do What](../../../modules/m05/who-may-do-what/README.md)

## Question 6

**Answer:** A. In the answer of a sale, `balance` may be `null` during a count.

What enters and what leaves follow opposite rules. The service may accept more than before, because the old program keeps sending what it always sent. It may not answer with something new in a field that already existed: a program that subtracts from `balance` receives `null` on the day of the count and stops. The longer `reference` and the larger `limit` only accept more, and the program ignores the new header.

**Lessons:** [Contract and Compatibility](../../../modules/m02/contract-and-compatibility/README.md), [Testing the Contract](../../../modules/m06/testing-the-contract/README.md)

## Question 7

**Answer:** D. Make `0006` come after `0005`, and test the two together with old data.

Alembic follows `down_revision` and not the size of the number, so today the history has two ends. As nobody has run them, changing `down_revision` of `0006` to `"0005"` gives one line again, and the test shows whether one disturbs the other. With `upgrade 0006`, the migration `0005` would never run, and nobody would notice until a column is missing. Going back does not remove the second end, and neither does another run of the pipeline. Each branch was right alone: only a check on the result of the merge sees this.

**Lessons:** [The Project Pipeline](../../../modules/m07/the-project-pipeline/README.md), [When to Migrate](../../../modules/m07/when-to-migrate/README.md)

## Question 8

**Answer:** B. `WHERE product_id = 7 AND id < 90000 ORDER BY id DESC LIMIT 51`

Inside the index, the rows of product 7 are together and already in the order of `id`. PostgreSQL enters at one point, walks backwards and stops after 51 rows, without sorting. The date and the warehouse are not in the index, so the two conditions that use them read the whole table, even with a `LIMIT`, because the order must be known first. In `product_id + 0`, the index has the column and not the result of the calculation. `EXPLAIN` showed this here with invented data: an index scan for the first one, and a sequential scan for the other three.

**Lessons:** [Indexes with Evidence](../../../modules/m03/indexes-with-evidence/README.md), [Lists and Reports](../../../modules/m04/lists-and-reports/README.md)

## Question 9

**Answer:** `9`

Only the open reservations hold units: 10 and 6 are 16, and 25 minus 16 leaves 9. The released units are free again. The delivered ones already left the balance, so subtracting them again would count them twice and give 4. Adding up every line would give 0. A correction follows the same rule as a sale, because units that were promised are not free, and a person must decide which customer waits.

**Lessons:** [Reservations](../../../modules/m04/reservations/README.md), [Business Rules in One Place](../../../modules/m04/business-rules-in-one-place/README.md)

## Question 10

**Answer:** C. Log in, move `expires_at` of its row to the past and expect 401.

The rule compares a stored moment with now. You cannot move now, but the row is yours, so changing the data puts the test exactly in the situation that matters. Waiting about as long as the token lives leaves the result to the speed of the machine. The value `expires_in` is only what the service says: without the condition in the query, it would still be 3600. And a false clock in Python changes nothing, because the comparison happens inside PostgreSQL.

**Lessons:** [A Test Plan by Risk](../../../modules/m06/a-test-plan-by-risk/README.md), [Adding Login to the Service](../../../modules/m05/adding-login/README.md)

## Question 11

**Answer:** A. Look in `pg_stat_activity` at who holds the connections and since when.

PostgreSQL answered, so the address is right: it refused because all the places are taken. The question is by whom. The view shows the program, the state and the start of each connection, and here the suspect is a report that opens connections and does not close them. A restart brings the sales back for a while and erases this evidence. A larger limit costs memory, and a program that never closes its connections fills it too. After the evidence, you may stop the report to help the shop, and correct it calmly.

**Lessons:** [Diagnosing a Failure](../../../modules/m08/diagnosing-a-failure/README.md)

## Question 12

**Answer:** C. Ask one person to count and type 50 real products, with a clock.

The doubt is about people, shelves and typing, so the experiment must include them. If 50 products take 50 minutes, 4,000 take about 67 hours of work, or 22 for each person, and the plan changes today. The script measures the database, which nobody doubts. The import screen is days of work before the first answer, and perhaps the right decision after it. An estimate with half added is still the same guess, only larger. Decide before you start which result would change the plan.

**Lessons:** [Risks and Unknowns](../../../modules/m01/risks-and-unknowns/README.md), [Estimating and Replanning](../../../modules/m01/estimating-and-replanning/README.md)

---

[Guide](../../../README.md) · [Back to the statements](../../../quizzes/mid/README.md)
