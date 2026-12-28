# Junior Quiz: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Question 1

**Answer:** C. The truck left without its list on Friday.

A fact is something that happened and that someone could show you: one truck, on one day, without its list. The printer is the solution that Marina imagined, so it is a wish, and a list on a phone might serve too. "Often" turns one case into a habit that nobody mentioned, so it is a good question for Marina. The duty of the service to print is your own conclusion, two steps away from what was said.

**Lessons:** [The Client and the Request](../../../modules/m00/the-client-and-the-request/README.md), [Asking the Right Questions](../../../modules/m01/asking-the-right-questions/README.md)

## Question 2

**Answer:** `3`

The two joins give 6 lines, one for each product in each warehouse, and `count(*)` counts all of them. `count(b.quantity)` counts only the lines where that column has a value. The three pairs without a row in `balances` bring `NULL` and stay out. The 0 of the lamps in South is a value like any other, so it counts: "zero units" and "no row" are two different facts.

**Lessons:** [Queries for Real Questions](../../../modules/m03/queries-for-real-questions/README.md)

## Question 3

**Answer:** A. `POST /counts`, which answers 201 with the new count

Each count is a new thing that stays, so the client asks the server to create one and receives 201. A `PUT` to one address replaces what is there, and last month's count would disappear. A `GET` must change nothing: a browser or a tool may repeat it without asking anyone. The name with the verb inside repeats what the method already says, and "ok" does not tell the client which count was created.

**Lessons:** [Resources and Operations](../../../modules/m02/resources-and-operations/README.md)

## Question 4

**Answer:** False

The row enters. The comparison of `NULL` with 0 is neither true nor false: it is unknown, and a `CHECK` refuses only what is false. That is why `quantity` in Stockhouse has two protections. `NOT NULL` refuses the missing number, and the `CHECK` refuses the negative one. Neither does the work of the other.

**Lessons:** [Rules in the Database](../../../modules/m03/rules-in-the-database/README.md)

## Question 5

**Answer:** D. The command receives an answer of HTTP, when it only needs to know what is missing.

The function knows that a product is missing. The number 404 is the way in which HTTP says it, and a command has no HTTP. With `NotFound` from `app/rules.py`, each caller decides how to say it: `app/errors.py` turns it into 404, and the command prints a sentence. The import would work outside a server, any exception undoes the transaction, and the time of one more layer cannot be noticed.

**Lessons:** [Layers and Dependencies](../../../modules/m02/layers-and-dependencies/README.md), [Business Rules in One Place](../../../modules/m04/business-rules-in-one-place/README.md)

## Question 6

**Answer:** `4`

Each turn of the loop opens a transaction of its own. The first one ends well, so `PLUG-3` stays. In the second one the row was already inserted, and the exception crosses `transaction` before the commit, so only that row disappears. The answer 3 would need one transaction around the whole loop. The answer 5 would mean that catching the exception outside also saves what it undid.

**Lessons:** [Recording Movements](../../../modules/m04/recording-movements/README.md), [Transfers and Transactions](../../../modules/m04/transfers-and-transactions/README.md)

## Question 7

**Answer:** B. The pair `warehouse_id` and `weekday`

One row is "one warehouse on one day of the week", so the pair is what makes it different from every other row. With `warehouse_id` alone, North could have only one row for the whole week. An `id` is always new, so two Mondays for North would enter with two numbers. With `opens_at` in the key, 8:00 and 9:00 on the same Monday are two different keys, which is exactly the mistake to avoid.

**Lessons:** [From Domain to Tables](../../../modules/m03/from-domain-to-tables/README.md)

## Question 8

**Answer:** B. The time, the route, the status and the request number

The time, the route, the status and the number are written by the service, so nobody can put a secret in them, and they are enough to count the refusals. The field `username` looks harmless, but in a hurry people type the password in the wrong box. Four letters make a password much easier to guess. The level `debug` only decides when a line is written: on the day that someone turns it on, every password enters.

**Lessons:** [Secrets of the Service](../../../modules/m05/secrets-of-the-service/README.md), [Logs That Answer Questions](../../../modules/m08/logs-that-answer-questions/README.md)

## Question 9

**Answer:** D. 40, accepted, and 41, refused

The last accepted value and the first refused one stand on the two sides of the limit. With `< 40`, the 40 is refused and the test fails. With the limit 41, the 41 is accepted and the test fails. The pair 39 and 40 never looks at the refusals, and 41 and 42 never look at what must be accepted, so each of them misses one mistake. With 1 and 100, both mistakes pass, because the two numbers are far from the limit.

**Lessons:** [Testing the Rules](../../../modules/m06/testing-the-rules/README.md), [Acceptance Criteria](../../../modules/m01/acceptance-criteria/README.md)

## Question 10

**Answer:** `5e0b7c93d1f2486a`

Three facts of the complaint must meet in one line: the person 2, the route of the delivery and a failure of the service, which is a status that starts with 5. The first line has the right person and route, but 409 is a refusal: the service worked and said no. The other 500 belongs to the person 3. With the number in hand, the line `defect` with the same number says which error it was.

**Lessons:** [Logs That Answer Questions](../../../modules/m08/logs-that-answer-questions/README.md)

## Question 11

**Answer:** A. The image is right: it has only what the service needs to run.

The image installs `runtime.txt`, and the tools of the tests live in `dev.txt`. The folder `tests` is not copied either. Nothing is broken: the tests run outside the image, with the packages of `dev.txt`. Building again gives the same content. The user without root reads the packages of the service without a problem, since the service itself runs. And adding `pytest` to `runtime.txt` would send to the shop a tool that nobody uses there and that someone must update.

**Lessons:** [An Image for Stockhouse](../../../modules/m07/an-image-for-stockhouse/README.md)

## Question 12

**Answer:** C. "A seller sees the open reservations of a product, with the reference of each one."

To prove that it is not met, you would show an open reservation of the product that is missing from the list, or a line without its reference. For "simple", "what matters", "complete" and "practical", each reader has a different answer, so the discussion only waits for the day of the delivery. The index is part of a solution, and "as fast as possible" has no number that could fail.

**Lessons:** [Writing Requirements](../../../modules/m01/requirements/README.md), [Issues and Milestones](../../../modules/m01/issues-and-milestones/README.md)

---

[Guide](../../../README.md) · [Back to the statements](../../../quizzes/junior/README.md)
