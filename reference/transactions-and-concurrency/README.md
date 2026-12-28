# Transactions and Concurrency

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

What keeps the stock right when several requests arrive together.

## session.begin()

Opens one transaction: everything inside happens, or nothing does. An exception undoes it.

**Syntax**

```python
with Session(engine) as session, session.begin():
    ...
```

**Example**

```python
# app/database.py gives this block a name, and app/stock.py uses it
with transaction(engine) as session:
    return once(session, key, request, work)
```

**Caution:** Two blocks are two transactions. If each side of a transfer has its own, a refusal can leave the units out of both warehouses.

**Learn:** [Transfers and Transactions](../../modules/m04/transfers-and-transactions/README.md) · [Documentation](https://docs.sqlalchemy.org/en/21/orm/session_basics.html#framing-out-a-begin-commit-rollback-block)

## Lost update

Names the defect of reading, deciding in the code and then writing without a lock. Two requests decide with the same old number.

**Syntax**

```text
A reads 5        B reads 5
A writes 4       B writes 4
Two units left the shelf, and the balance lost only one
```

**Example**

```text
python ../backend-capstone-study-guide/practice/m01/risks-and-unknowns/oversell.py
(20 sellers and 5 units, shortened)
sales accepted:        20
sold without stock:    15
```

**Caution:** `CHECK (quantity >= 0)` does not stop it, because each written value is valid. Lock the row before you read it.

**Learn:** [Risks and Unknowns](../../modules/m01/risks-and-unknowns/README.md) · [Documentation](https://www.postgresql.org/docs/17/transaction-iso.html#XACT-READ-COMMITTED)

## FOR UPDATE

Reads a row and keeps it locked until the end of the transaction. Whoever comes later waits, and then sees the new value.

**Syntax**

```sql
SELECT column FROM table_name WHERE key = VALUE FOR UPDATE
```

**Example**

```python
# app/stock.py, the last lines of locked_balance
session.execute(insert(Balance).values(**here, quantity=0).on_conflict_do_nothing())
return session.scalars(select(Balance.quantity).filter_by(**here).with_for_update()).one()
```

**Caution:** A row that does not exist cannot be locked. That is why the function first creates a balance of 0.

**Learn:** [Simultaneous Requests](../../modules/m04/simultaneous-requests/README.md) · [Documentation](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-ROWS)

## ON CONFLICT DO NOTHING

Inserts a row only if it is not there yet. The database decides, also when two requests arrive together or when the seed runs twice.

**Syntax**

```sql
INSERT INTO table_name (...) VALUES (...) ON CONFLICT (column) DO NOTHING RETURNING id
```

**Example**

```python
# app/catalog.py
new = insert(Product).values(sku=sku, name=name).on_conflict_do_nothing(index_elements=["sku"])
if session.scalar(new.returning(Product.id)) is None:
    raise AlreadyExists(f"There is already a product {sku}.")
```

**Caution:** When nothing was inserted, `RETURNING` gives no row, and not the old one. The code must treat this case.

**Learn:** [Seed Data](../../modules/m03/seed-data/README.md) · [Documentation](https://www.postgresql.org/docs/17/sql-insert.html#SQL-ON-CONFLICT)

## Fixed lock order

Avoids that two requests wait for each other forever: everyone locks the rows in the same order.

**Syntax**

```python
for key in sorted(keys):
    lock(key)
```

**Example**

```python
# app/stock.py: North and then South, whatever the direction of the transfer
balances = {code: change_balance(session, person, sku, code, changes[code], rules.TRANSFER)[1]
            for code in sorted(changes)}
```

**Caution:** The order of the request, origin first, is not a fixed order. Two opposite transfers would lock in opposite orders.

**Learn:** [Simultaneous Requests](../../modules/m04/simultaneous-requests/README.md) · [Documentation](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-DEADLOCKS)

## deadlock detected

The text of the error when two transactions wait for each other. PostgreSQL cancels one of them, and the other continues.

**Syntax**

```text
A locks row 1        B locks row 2
A waits for row 2    B waits for row 1
```

**Example**

```text
DeadlockDetected: deadlock detected
DETAIL:  Process 696 waits for ShareLock on transaction 2546; blocked by process 695.
Process 695 waits for ShareLock on transaction 2547; blocked by process 696.
```

**Caution:** In Stockhouse, the canceled request would receive 503. Trying again hides the cause: correct the order of the locks.

**Learn:** [Testing Simultaneous Requests](../../modules/m06/testing-simultaneous-requests/README.md) · [Documentation](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-DEADLOCKS)

## pg_advisory_xact_lock

Locks a name, and not a row. Two copies that start the migrations together run them one after the other.

**Syntax**

```sql
SELECT pg_advisory_xact_lock(NUMBER)
```

**Example**

```python
# migrations/env.py
context.execute("SELECT pg_advisory_xact_lock(hashtext('stockhouse ' || current_schema()))")
context.run_migrations()
```

**Caution:** It protects only who asks for the same name. SQL typed by hand passes without waiting.

**Learn:** [When to Migrate](../../modules/m07/when-to-migrate/README.md) · [Documentation](https://www.postgresql.org/docs/17/functions-admin.html#FUNCTIONS-ADVISORY-LOCKS)

## pg_blocking_pids

Says which connection another one is waiting for. Use it when a request seems to have stopped, or in a test.

**Syntax**

```sql
SELECT pg_blocking_pids(PID)
```

**Example**

```text
SELECT pid, pg_blocking_pids(pid) AS waits_for FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0

pid  waits_for
87   [86]
(1 rows)
```

**Caution:** No rows means that nobody waits now. A moment later the answer may change, so ask again while the problem lasts.

**Learn:** [Testing Simultaneous Requests](../../modules/m06/testing-simultaneous-requests/README.md) · [Documentation](https://www.postgresql.org/docs/17/functions-info.html#FUNCTIONS-INFO-SESSION)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Migration Steps](../migration-steps/README.md) · [Next: Access and Security Checks](../access-and-security-checks/README.md)
