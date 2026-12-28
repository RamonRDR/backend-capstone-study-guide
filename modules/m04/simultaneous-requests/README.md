# Simultaneous Requests

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Reproduce a sale beyond the stock and stop it with a lock inside the transaction

## Prerequisites

[Reservations](../reservations/README.md), with your changes undone and all the tests passing.

## Concepts

In M01, an [experiment that is wrong on purpose](../../../practice/m01/risks-and-unknowns/oversell.py) sold 20 units when there were 5. Your service has the same gap: `read_balance` reads, the rule decides, and only then the balance is written. Between the reading and the writing, another request can read the same number. The transaction does not close the gap. It makes the writes of one request go together, and does not stop two requests from reading the same balance.

`SELECT ... FOR UPDATE` closes it. It reads the row and locks it until the transaction ends. Whoever asks for the same row with `FOR UPDATE` waits, and then receives the number that the first one left. Plain reads do not wait.

The other options had their own price:

- One `UPDATE` with the condition inside is short, but the condition would also have to add up the reservations, and the rule would move from Python to the SQL.
- The `SERIALIZABLE` level lets PostgreSQL find the conflict and refuse one side, but then every operation needs code to try again.

The cost of the lock is waiting. Sales of the same product in the same warehouse form a line, so nothing slow may happen while the row is locked.

## Examples

Add the test of Q1 to the end of `tests/test_stock.py`, and run it a few times:

```python
def together(count, work):
    with ThreadPoolExecutor(count) as pool:
        return list(pool.map(work, range(count)))


def test_twenty_sellers_and_five_units(shop):
    sell(shop, 20)
    codes = together(20, lambda _: sell(shop, 1).status_code)
    assert (codes.count(201), codes.count(409)) == (5, 15)
    assert units(shop)[0] == (0, 0)
```

```bash
python -m pytest -q tests/test_stock.py -k twenty
```

The number changes with the luck of each run. To see the defect every time, make the gap wider. Replace the last line of `read_balance` with these, only for now:

```python
    found = session.scalars(select(Balance.quantity).filter_by(**here)).one()
    __import__("time").sleep(0.1)  # temporary: everyone reads before anyone writes
    return found
```

Run the test again. Then keep the pause and add the lock, `.with_for_update()`, right before `.one()`. Run it once more. At the end, remove the pause and give the function a name that tells the next person what it does. The callers `change_balance` and `reserve` need the new name too:

```python
def locked_balance(session: Session, product: int, warehouse: int) -> int:
    """Read the balance and keep its row until the end of the transaction. Whoever comes later waits."""
    here = {"product_id": product, "warehouse_id": warehouse}
    session.execute(insert(Balance).values(**here, quantity=0).on_conflict_do_nothing())
    return session.scalars(select(Balance.quantity).filter_by(**here).with_for_update()).one()
```

## Expected results

Measured here, on Linux with PostgreSQL 17 in Docker:

| Version | Sales accepted, with 5 units | Time of the test |
|---|---|---:|
| No lock, 8 runs | From 15 to 20 | 0.6 s |
| No lock, with the pause, 4 runs | 20 every time | 0.7 s |
| Lock, with the pause, 3 runs | 5 every time | 2.5 s |
| Lock, no pause, 3 runs | 5 every time | 0.6 s |

The third line shows the queue: with a pause of 0.1 s inside the lock, twenty sellers need two seconds. Without the lock, the fixture also complained in each run, with lines such as `(1, 1, 3, -15)`: the balance says 3 and the history says -15. No `CHECK` helped, because each seller wrote a number that was not negative.

## Common errors

A lock in Python, such as `threading.Lock`: a second copy of the service does not see it. Reading first and locking later: the old number is already in your hand, so read with the lock. Forgetting it in one operation: the lock protects only from those who also ask for it, and this is why `reserve` uses the same function.

## Safety

Remove the pause before you commit: `git diff` must show no `sleep`. A pause while a row is locked stops every seller of that product. For the same reason, never wait for a person or for another service inside a transaction.

## Guided activity

1. M01 promised a repaired experiment: [oversell_fixed.py](../../../practice/m04/simultaneous-requests/oversell_fixed.py). This is the whole difference in the seller:

```diff
-    seen = connection.execute("SELECT quantity FROM oversell_experiment").fetchone()[0]
-    time.sleep(pause)  # the seller talks to the customer
-    if seen < 1:
-        return False
-    connection.execute("UPDATE oversell_experiment SET quantity = %s", (seen - 1,))
-    return True
+    with connection.transaction():
+        seen = connection.execute("SELECT quantity FROM oversell_experiment FOR UPDATE").fetchone()[0]
+        time.sleep(pause)  # the seller talks to the customer
+        if seen < 1:
+            return False
+        connection.execute("UPDATE oversell_experiment SET quantity = %s", (seen - 1,))
+        return True
```

Predict its five lines, without options and with `--sellers 5`. Then predict what happens if `FOR UPDATE` stays and the line `with connection.transaction():` goes away. These connections use autocommit.

```bash
python ../backend-capstone-study-guide/practice/m04/simultaneous-requests/oversell_fixed.py
python ../backend-capstone-study-guide/practice/m04/simultaneous-requests/oversell_fixed.py --sellers 5
```

2. A transfer locks two rows. Add this test and run it with `-k opposite`. Explain the answers 503 and the slow run, and repair `transfer` with one word:

```python
def test_opposite_transfers_do_not_block_each_other(shop):
    assert move(shop, 12).status_code == 201
    codes = together(20, lambda number: move(shop, 1, *(("NORTH", "SOUTH") if number % 2 else ("SOUTH", "NORTH"))).status_code)
    assert codes == [201] * 20 and units(shop) == [(13, 13), (12, 12)]
```

3. Write `docs/decisions/0004-lock-the-balance-before-reading-it.md` with the options, the price and what would make you look again. Add it to the list.

Compare with the [answer](../answers/README.md#simultaneous-requests). For more about locks, see [locking and concurrency](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m07/locking-concurrency/README.md).

## Summary

Lock the row, read it, decide and write, all in one short transaction. Whoever changes what is available asks for the same lock, and two locks are always taken in the same order.

## Navigation

[Guide](../../../README.md) · [Previous: Reservations](../reservations/README.md) · [Next: Safe Retries](../safe-retries/README.md)
