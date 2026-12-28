# M06: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## A Test Plan by Risk

1. One possible order, with the state of 0.4:

| Risk | Level | Today |
|---|---|---|
| Two sales pass through the same units | Simultaneous requests | `test_stock.py`, with some luck |
| A rule accepts what it should refuse | The rule alone | `test_rules.py` |
| A migration loses or changes old rows | Migrations with data | Nobody: `test_database.py` migrates only empty tables |
| An operation is open, or a role does too much | Through the API, for each operation | `test_access.py` |
| A program that uses the API stops working | The contract alone, compared with the old one | Nobody |
| A list repeats or loses lines | Through the API | `test_catalog.py` |

The contract is a level that the first table did not have. It needs no database and no request, because FastAPI writes it from the code. The two "nobody" become lessons of this module.

2. The milestone leaves out speed with many people, because nobody asked for a number; PostgreSQL, FastAPI and scrypt, which have their own tests; and the network between the shop and the service.

A good plan has an order that you can defend with a loss, a level with a reason, at least one honest "nobody", and a part that is left out on purpose. The complete page is in `stockhouse/0.5/docs/testing.md`.

[Back to the lesson](../a-test-plan-by-risk/README.md)

## Testing the Rules

1. When everything is set aside, everything can be sold again. In Python, `0 or balance` gives `balance`, so an available quantity of zero becomes the whole shelf. The table had zero available only with an empty shelf, where the result is the same, and in a purchase, which is never refused.

2. North has 25 lamps, all set aside, and someone wants one: `(25, 25, -1, 0)`. The loop stopped at a balance of 1, which is correct and says little. This example can go to `docs/acceptance.md`.

```text
FAILED tests/test_rules.py::test_the_refusal_says_how_many_are_available[25-25--1-0]
1 failed, 19 passed in 0.04s
```

The files of the milestone do not have this case, so from here on your suite has one test more than they do.

3. The first change fails in three places: the loop, 10 of 25 with 20 set aside, and your new case. In the others nothing is set aside, and the two numbers are equal. The second change fails nowhere, not even in 35,216 cases, and no test is missing: units arriving are never more than what is available, because that number is never below zero. The two versions do the same. The condition is there for the reader, and to let a purchase enter if a defect ever left the available quantity below zero.

4. Both answers are good. The milestone keeps only the table, because the rule is short and the case that the loop found is now an example. If the rule grows, with a minimum stock for instance, the loop is worth its place. This guide deletes `test_lab.py` here.

[Back to the lesson](../testing-the-rules/README.md)

## Testing with PostgreSQL

1. Two tests fail, both about the header `Idempotency-Key`. The key `till-1-0042` stayed from an earlier test, so the service gives the saved answer or refuses the request. Alone, the same test passes. A test whose result depends on its neighbors is the sign of a state that leaks.

```text
FAILED tests/test_stock.py::test_a_repeated_request_changes_the_stock_once - ...
FAILED tests/test_stock.py::test_a_key_belongs_to_one_request - AssertionErro...
```

2. Every test that uses the database stops with an error, because `movements` points to `products`. PostgreSQL empties a table that others point to only when they are in the same command:

```text
DETAIL:  Table "movements" references "products".
HINT:  Truncate table "movements" at the same time, or use TRUNCATE ... CASCADE.
```

So a forgotten table with a foreign key is noisy, and one without it, such as `request_keys`, is silent. Do not follow the hint about `CASCADE`: it would hide that the list is incomplete.

3. Everything passes, which is good news: no test depends on the number of a row. The option stays because the numbers in a failure are then the same at every run, and easier to compare.

4. In one try here, one run passed and the other ended with `44 passed, 105 errors`, because the second one deleted the schema of the first. Your numbers will be different. With a schema for each run, both passed. The last lesson of this module uses this.

5. A good page has the measured times, the option that undoes a transaction with the reason that refused it, and an uncomfortable consequence. The one of the milestone says that a new table must be in the models, or nobody cleans it.

[Back to the lesson](../testing-with-postgresql/README.md)

## Testing the Contract

1. Four breaking changes, and both tests fail. One line of the code reached three operations:

```text
POST /movements: the maximum of quantity is now 100000.0
POST /movements: the minimum of quantity is now -100000.0
POST /reservations: the maximum of quantity is now 100000.0
POST /transfers: the maximum of quantity is now 100000.0
4 breaking change(s).
```

2. `0 breaking change(s).`, and only `test_the_promise_is_up_to_date` fails. The change is compatible.
3. The same result, but it deserves a doubt. A client that has a color for each of the three states receives one that it does not know. If the contract tells clients to accept unknown states, it is compatible. If not, it breaks someone.
4. Also `0 breaking change(s).`, and this one is the worst of the four. The field and the type are the same, and a token of 60 minutes looks like one of 60 seconds. The tool compares shapes, and this is a change of meaning.

Accept 2 with a `save`. For 1, first ask who sends more than 100,000 units, and if the answer is "nobody", announce it in the changelog. For 3, write the rule in the contract before the state appears. Refuse 4: a new field, `expires_in_minutes`, says the same without changing the old one.

This is why the second test exists. It fails in all four, so in all four a person must look at the difference of `contract.json` before saying yes.

[Back to the lesson](../testing-the-contract/README.md)

## Testing Simultaneous Requests

1. The reservation is different:

```text
E       assert (201, None) == (409, 5)
E       assert (201, None) == (409, 5)
E       AssertionError: nobody waited for the lock
```

A sale and a transfer read the old 25, decide that 10 may leave, and then stop at their own `UPDATE`, because the first seller holds the row. Someone is blocked, but too late: the decision was already made, and the answer is 201. A reservation does not change the balance, so without the lock it never waits for anyone.

2. It passes in both cases, five times out of five here. The first seller finished before the second one read anything, so the two never met. The test looks the same, has the same name, and proves nothing. This is the most dangerous kind of green.

3. The three cases fail with `nobody waited for the lock`, although someone is waiting. Inside a transaction, PostgreSQL collects the information about the sessions at the first question and repeats it until the end. The test asked too early, received zero, and then read the same zero for 5 seconds. The manual describes this in [viewing statistics](https://www.postgresql.org/docs/17/monitoring-stats.html). `pg_locks` is read again each time. This mistake was really made while writing milestone 0.5. Write a comment about it above your query, as the milestone does.

[Back to the lesson](../testing-simultaneous-requests/README.md)

## Testing Migrations

1. One test fails, the one that starts from 0002:

```text
E             Right contains one more item: (3, -3, 'correction')
FAILED tests/test_migrations.py::test_the_data_of_an_older_version_survives[0002]
```

In the case of 0003, the rows entered after that migration had already run, so its `DELETE` never saw them. Each step that touches data needs a test that starts **before** it. The suite of 0.4 has no such test: with the same line planted, its 150 tests passed here.

2. One test fails, with `DID NOT RAISE IntegrityError`: `test_going_back_stops_when_it_would_lose_a_transfer`. The defense would be "the downgrade must always work". But then it removes lines from the history, and the balances do not change with them, so the two disagree. A way back that stops gives a person the time to decide. When a version really cannot go back is a subject of M07.

3. Four of the six fail. The two that start from an older version stop with the message that Marina's database would give:

```text
column "unit" of relation "products" contains null values
```

The test that keeps the history on the way back fails because its old rows have no `unit`. The comparison with the models fails for another reason: nobody added the column to `app/models.py`. That one would become quiet as soon as you did it, and the other three would still be right. The way to add such a column in steps is in [Changing a Table in Use](../../m03/changing-a-table-in-use/README.md).

[Back to the lesson](../testing-migrations/README.md)

## Judging the Suite

1. The test sets aside 20 of the 25 lamps. Without the lock, a second delivery also finds the state "open", and tries to take 20 more. Only 5 are left, so the rule of the **stock** refuses it with 409, the same status that the test expects from a closed reservation. The right answer came for the wrong reason. With 5 lamps, the shelf has enough for more deliveries, and only the state can stop them:

```python
def test_a_reservation_is_delivered_once_by_twenty_requests(shop):
    number = set_aside(shop, 5).json()["id"]
    codes = together(20, lambda _: shop.post(f"/reservations/{number}/deliver").status_code)
    assert (codes.count(200), codes.count(409)) == (1, 19) and units(shop)[0] == (20, 20)
```

This test still depends on luck: the requests must meet. When we planted the defect twenty times, it was missed four. The file that you copy in item 3 removes the luck: the test plays the first of the twenty deliveries, holds the row, and frees it only when another one waits.

2. The test of the milestone. After each action the available quantity must be equal to the balance:

```python
def test_closed_reservations_do_not_reduce_what_is_available(shop):
    for action in ("release", "deliver"):
        number = shop.post("/reservations", json={
            "sku": "CABLE-10", "warehouse": "NORTH", "quantity": 5, "reference": "ORDER-7"}).json()["id"]
        shop.post(f"/reservations/{number}/{action}")
    first = shop.get("/products").json()["items"][0]
    assert (first["quantity"], first["available"]) == (60, 60)
```

Cables start with 65: the first 5 come back, and the next 5 leave.

3. `test_the_promise_is_up_to_date` fails, because the version is part of the contract. `python tools/contract.py` shows no breaking change, so `python tools/contract.py save` is right. Then, here:

```text
176 passed in 16.79s
12 of 12 defects caught.
Milestone 0.5, database running: 0 problem(s).
```

The comparison names `test_rules.py`, with your case of 25 lamps all set aside, any other test that you wrote and kept, and perhaps `__pycache__` folders.

4. Units set aside in North would block sales in South. Marina would see boxes on the shelf of South and a service that says that none is available. The new line of the list, after a comma:

```json
{"name": "units set aside in North block South", "file": "app/stock.py", "old": "product_id=product, warehouse_id=warehouse, state=rules.OPEN", "new": "product_id=product, state=rules.OPEN"}
```

```text
MISSED  units set aside in North block South
0 of 1 defects caught.
```

The judge misses it, even with the finished suite: every test of reservations uses only North. One possible test, in `tests/test_stock.py`:

```python
def test_units_set_aside_in_north_do_not_block_south(shop):
    assert move(shop, 10).status_code == 201  # 15 in North and 10 in South
    assert set_aside(shop, 15).status_code == 201  # everything in North
    body = {"sku": "LAMP-E27", "warehouse": "SOUTH", "reason": "sale", "quantity": 10}
    assert shop.post("/movements", json=body).status_code == 201
    assert units(shop) == [(15, 0), (0, 0)]
```

Now `python tools/judge.py "block South"` says `caught`. The files of the milestone stay at twelve, and your suite sees more than ours. Keep it that way.

[Back to the lesson](../judging-the-suite/README.md)
