# Testing Simultaneous Requests

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Write a repeatable test that fails without the lock and passes with it

## Prerequisites

[Testing the Contract](../testing-the-contract/README.md), with your changes undone. Now copy the complete contract tests, which also test the tool itself, and commit:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_contract.py tests/
```

## Concepts

The test of M04 sends 20 sales together and expects exactly 5 accepted. It looks solid, but nothing in it makes two requests meet. The threads start, and the operating system decides who runs when. If two sellers never read between the reading and the writing of another, a service without the lock passes. The defect is there, and the test is green.

A repeatable test decides the order. The test itself plays the first seller, with its own connection:

1. Lock the balance of 25 lamps, and do not finish.
2. Send the second sale through the API, in another thread.
3. Wait until PostgreSQL says that someone is blocked by this connection.
4. Write 5 and commit. The second sale continues now, and must see 5.

Step 3 is the heart. A `sleep` in its place is a guess about the speed of the machine.

## Examples

Create `tests/test_simultaneous.py`:

```python
"""Requests that meet. The first tests decide the order themselves, so they do not depend on luck."""
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import text

LAMP = {"sku": "LAMP-E27", "warehouse": "NORTH"}
BALANCE = "FROM balances WHERE product_id = (SELECT id FROM products WHERE sku = 'LAMP-E27') AND quantity = 25 FOR UPDATE"


def wait_for_someone_blocked(connection, seconds=5):
    """Ask PostgreSQL whether a request waits for this connection, in place of guessing a time to sleep."""
    waiting = text("SELECT count(*) FROM pg_locks WHERE NOT granted AND pg_backend_pid() = ANY(pg_blocking_pids(pid))")
    limit = time.monotonic() + seconds
    while time.monotonic() < limit:
        if connection.scalar(waiting):
            return
        time.sleep(0.01)
    raise AssertionError("nobody waited for the lock")


@pytest.mark.parametrize(("path", "body"), [
    ("/movements", LAMP | {"reason": "sale", "quantity": 10}),
    ("/transfers", {"sku": "LAMP-E27", "origin": "NORTH", "destination": "SOUTH", "quantity": 10}),
    ("/reservations", LAMP | {"quantity": 10, "reference": "ORDER-7"})])
def test_a_request_waits_and_then_sees_the_new_balance(shop, engine, path, body):
    """The first seller took 20 of the 25 lamps and did not finish. The second one must not decide with the old 25."""
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        assert first.scalar(text("SELECT quantity " + BALANCE)) == 25
        second = pool.submit(shop.post, path, json=body)
        try:
            wait_for_someone_blocked(first)
            first.execute(text("UPDATE balances SET quantity = 5 WHERE quantity = 25"))
            first.execute(text("INSERT INTO movements (product_id, warehouse_id, change, reason) "
                               "SELECT product_id, warehouse_id, -20, 'sale' FROM balances WHERE quantity = 5"))
        finally:
            first.commit()
        response = second.result(timeout=10)
    assert (response.status_code, response.json().get("available")) == (409, 5)
```

`pg_locks` lists who waits for a lock, and `pg_blocking_pids` says who is in front. The `finally` frees the second request even when the wait fails. Without it, the pool would wait forever.

To see what luck means, add a test only for today, in `tests/test_lab.py`. One lamp is left, and 2 or 20 sellers want it, 20 times each:

```python
import pytest
from concurrent.futures import ThreadPoolExecutor

SALE = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 1}


@pytest.mark.parametrize("run", range(20))
@pytest.mark.parametrize("sellers", [2, 20])
def test_one_unit(shop, sellers, run):
    shop.post("/movements", json=SALE | {"quantity": 24})
    with ThreadPoolExecutor(sellers) as pool:
        codes = list(pool.map(lambda _: shop.post("/movements", json=SALE).status_code, range(sellers)))
    assert codes.count(201) == 1
```

Everything passes with the lock. Now remove `.with_for_update()` from `locked_balance`, in `app/stock.py`, and run both files, each one a few times.

## Expected results

How many runs noticed the missing lock, on Linux with PostgreSQL 17 in Docker:

| Test, without the lock | Noticed |
|---|---:|
| 2 sellers, 1 lamp | 1 of 60 |
| 20 sellers, 1 lamp | 39 of 60 |
| The test of M04: 20 sellers, 5 lamps | 10 of 10 |
| The new test, in each of its three operations | 10 of 10 |

The test of M04 did well here, on one machine. Nobody promises the same on another one, and the first two lines show how much it depends on the numbers. The new test finds it by construction, and also says which operation forgot the lock. Keep both: the old one is Q1 as Marina would see it.

## Common errors

Repeating a test until it passes: a test that fails sometimes is telling you something, so find what decides the order. A lock test that never saw the version without the lock: it may prove nothing. Waiting without a limit: the day the lock disappears, the suite hangs in place of failing.

## Safety

A connection that locks a row and never finishes stops everyone who sells that product. In the test, the limit of 5 seconds and the `finally` prevent it, and everything happens in the schema of the tests. Do not try this against a database in use.

## Guided activity

1. With the lock still removed, the three cases do not fail with the same message. Which one is different, and why? Look at what each operation writes.
2. In the test, replace `wait_for_someone_blocked(first)` with `pass`. Predict the result without the lock, and then with it.
3. Undo both changes. Someone finds the query with `pg_blocking_pids` hard to read and prefers this one. Try it, with the lock in place, and explain what you see:

```sql
SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = 'Lock'
```

Delete `tests/test_lab.py`, undo everything and commit the new test. Compare with the [answer](../answers/README.md#testing-simultaneous-requests).

## Summary

Do not hope that two requests meet: hold the first one, wait until the second one is really blocked, and only then continue. And see the test fail without the lock before you trust it.

## Navigation

[Guide](../../../README.md) · [Previous: Testing the Contract](../testing-the-contract/README.md) · [Next: Testing Migrations](../testing-migrations/README.md)
