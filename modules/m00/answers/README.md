# M00: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## What a Capstone Is

1. Proves it, if the original request and your list are both in the repository. Ask to see one point that was left out, and the reason.
2. Does not prove it. A service on one laptop, with invented data, says nothing about that number. Ask for a measurement, with the machine, the data and the requests used, or take the sentence out.
3. Proves it in part, at most. Small commits, clear notes and answers to a review show good habits. They do not show months of work with other people.
4. Proves it in part, until someone tries. Ask another person to follow the instructions on a machine that never had the project, and write down where they stopped.

Your own sentence is good when it names something that another person can check, such as "I can find and fix a defect that a user describes".

[Back to the lesson](../what-is-a-capstone/README.md)

## Readiness Check

1. Two rows. `CABLE` adds up to 0, so `HAVING` removes it. To review: [HAVING](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m03/having/README.md).

```text
LAMP    6
SWITCH  7
```

2. It starts with 4. The server works and understood the request; the request does not fit the current stock. The guide uses 409. A status that starts with 5 would tell the client that the service is broken and that trying again may help. To review: [client errors](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m02/client-errors/README.md).

3. The change that you already made goes with you to the new branch. To review: [create and switch](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/branches/01-create-and-switch/README.md).

```bash
git switch -c fix-balance
git add stock.py
git commit -m "fix: refuse a change that leaves the balance below zero"
```

4. The status 422, because `abc` is not a whole number. The function does not even run. To review: [first application](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m00/first-application/README.md).

5. The rule that skips a change which would leave the total below zero. Without the `if`, the test still passes. To review: [boundary values](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m02/boundary-values/README.md).

```python
def test_balance_skips_a_change_that_would_go_below_zero():
    assert balance([10, -4, -8]) == 6
    assert balance([10, -10]) == 0
```

With four or five correct answers, go on. With two or three, review those subjects and go on. With none or one, study the earlier guides first, because here the subjects appear together.

[Back to the lesson](../readiness-check/README.md)

## The Client and the Request

One possible table:

| Sentence | Fact | Wish | Doubt |
|---|---|---|---|
| 4 | Products move between warehouses, and for hours they are in neither spreadsheet | Know where everything is at any moment | Do you want to see "on the way", or is it enough that they leave one side and enter the other? |
| 5 | Products are set aside for customers | None said | How long do they stay aside, and who can release them? |
| 6 | Numbers are corrected by hand today | Limit who corrects, and know who did it | Who are "some people"? Can a seller see the corrections? |
| 7 | None | An app with charts, "nice to have" | What do you want to decide when you look at the charts? |
| 8 | None | Trust the system, and have it soon | What happens in the shop if it stops for one hour? Which date matters, and why? |

The two marked here are the ones of sentences 5 and 4. The answer about products set aside decides whether the available quantity is different from the quantity on the shelf. The answer about boxes on the way decides whether a transfer is one step or two. Both change the tables and the rules. The charts, on the other hand, can wait without changing anything else.

[Back to the lesson](../the-client-and-the-request/README.md)

## The Stockhouse Project

1. `app/database.py`. If the way to connect changes, only this file changes.
2. From the environment variable `STOCKHOUSE_DATABASE_URL`, read in `app/settings.py`. Without it, the service refuses to start and the error names the variable. It never shows the value, because the value carries a password.
3. None. Milestone 0.1 only proves that the service starts, reaches the database and reports its state. That is useful for the team, but Marina still cannot do anything with it. Say this honestly when you show it.

[Back to the lesson](../the-stockhouse-project/README.md)

## Preparing the Environment

1. One test fails, the one that expects a ready service. The other eight pass: the service starts and is alive, and it says that it is not ready.

```text
FAILED tests/test_service.py::test_ready_when_the_database_answers
1 failed, 8 passed in 0.17s
```

2. The three tests that need the real address stop with an error, before they begin. The other six do not use the variable:

```text
RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
6 passed, 3 errors in 0.15s
```

The second one is easier, because the message names what to fix. In the first one, the test only shows 503 in place of 200. The service cannot know whether the port is wrong or the server is stopped, so you must check the address and the server. This is why it is good to refuse a bad configuration at the start, whenever the service can recognize it.

[Back to the lesson](../preparing-the-environment/README.md)

## Running the First Milestone

1. With the database running, the checker finds nothing wrong. With it stopped, it finds the problem:

```text
problem: GET /ready: expected 503, got 200
Milestone 0.1, database stopped: 1 problem(s).
```

2. The test below fails, because it expects 503 and receives 200. It builds the service with an address where nothing listens, so your database keeps running:

```text
FAILED tests/test_service.py::test_alive_but_not_ready_without_the_database
1 failed, 8 passed in 0.17s
```

3. The question costs one very short query, and it is the whole point of `/ready`. An answer that never changes gives no information. If the cost ever became a problem, you could keep the answer for a few seconds, after measuring.

[Back to the lesson](../running-the-first-milestone/README.md)

## Your Working Rhythm

1. All ten tests pass. The message got worse and nobody noticed: the tests only check that it names the variable. The part that helps the reader to fix the problem has no test.

2. The smallest test is one more line in the test that already checks the message. `PREFIX` also joins the import at the top of the file:

```python
from app.settings import DATABASE_URL, PREFIX, Settings, load_settings
```

```python
        load_settings(environment)
    assert PREFIX in str(error.value)
    assert "secret" not in str(error.value)
```

While the words are missing, four cases fail. With the message back, everything passes:

```text
4 failed, 6 passed in 0.19s
10 passed in 0.17s
```

A good message for the commit is "test: check that the error shows the expected start". No note is needed, because there was no choice to explain.

3. Four cycles, in this order: fix the health check, because someone is waiting for it; rename the variable, alone, so that the review is easy; create the products table; update the README in the same cycle as the change that it describes, or alone if it was already wrong. The table needs a note, because its keys and columns are choices that are expensive to change later.

[Back to the lesson](../working-rhythm/README.md)
