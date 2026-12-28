# Testing Patterns

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Ways to prove the rules of Stockhouse, with a real PostgreSQL where it matters.

## Risk, level, test

Chooses where to test: the cheapest level that can see the defect. The order is the one of the risks.

**Syntax**

```text
| Risk | Level of the test | File |
```

**Example**

```text
| Two sales pass through the same units | Simultaneous requests, with a real PostgreSQL | test_simultaneous.py |
| A rule accepts what it should refuse | The rule alone, without server and database | test_rules.py |
```

**Caution:** Testing everything through the API makes a slow suite that people stop running. Testing only alone never sees a missing lock.

**Learn:** [A Test Plan by Risk](../../modules/m06/a-test-plan-by-risk/README.md) · [Documentation](https://docs.pytest.org/en/stable/explanation/anatomy.html)

## @pytest.mark.parametrize

Runs the same test for each line of a table, and each line passes or fails alone.

**Syntax**

```python
@pytest.mark.parametrize(("INPUT", "EXPECTED"), [(1, 2), (3, 4)])
def test_name(INPUT, EXPECTED): ...
```

**Example**

```python
# tests/test_rules.py
@pytest.mark.parametrize(("balance", "reserved", "change", "after"), [
    (25, 0, -10, 15), (25, 0, -25, 0), (25, 20, -5, 20), (0, 0, 40, 40), (25, 25, 1, 26)])
def test_what_is_available_may_leave(balance, reserved, change, after):
    assert rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH") == after
```

**Caution:** Write the expected value by hand. A formula copied from the code repeats its mistake.

**Learn:** [Testing the Rules](../../modules/m06/testing-the-rules/README.md) · [Documentation](https://docs.pytest.org/en/stable/how-to/parametrize.html)

## pytest.raises

Proves that a rule refuses, and lets you check what the refusal says.

**Syntax**

```python
with pytest.raises(ERROR) as refusal:
    ...
```

**Example**

```python
# tests/test_rules.py
with pytest.raises(rules.NotEnoughUnits) as refusal:
    rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH")
assert refusal.value.extra == {"available": available}
```

**Caution:** It also accepts the subclasses of the error. With `Refusal`, any refusal would pass, so name the exact one.

**Learn:** [Business Rules in One Place](../../modules/m04/business-rules-in-one-place/README.md) · [Documentation](https://docs.pytest.org/en/stable/how-to/assert.html#assertions-about-expected-exceptions)

## TRUNCATE ... RESTART IDENTITY

Gives each test empty tables, with the numbers starting from 1, without running the migrations again.

**Syntax**

```sql
TRUNCATE table_name, table_name RESTART IDENTITY
```

**Example**

```python
# tests/conftest.py, shortened
names = ", ".join(table.name for table in Base.metadata.sorted_tables)
with shared_engine.begin() as connection:
    connection.execute(text(f"TRUNCATE {names} RESTART IDENTITY"))
```

**Caution:** It deletes everything in these tables. The suite runs it only in a schema of its own, never in the data that you loaded.

**Learn:** [Testing with PostgreSQL](../../modules/m06/testing-with-postgresql/README.md) · [Documentation](https://www.postgresql.org/docs/17/sql-truncate.html)

## Check after every test

Looks for a disagreement between balance and history after each test of the stock, also where nobody thought of it.

**Syntax**

```python
@pytest.fixture(autouse=True)
def name():
    yield
    assert ...
```

**Example**

```python
# tests/test_stock.py
@pytest.fixture(autouse=True)
def the_history_explains_every_balance(session):
    yield
    session.rollback()
    assert session.execute(text(DISAGREEMENTS)).all() == []
```

**Caution:** `autouse` works only in its own file, or everywhere if it is in `conftest.py`. Without `rollback`, a transaction that the test left broken would make the check itself fail.

**Learn:** [Recording Movements](../../modules/m04/recording-movements/README.md) · [Documentation](https://docs.pytest.org/en/stable/how-to/fixtures.html#autouse-fixtures-fixtures-you-don-t-have-to-request)

## Contract test

Fails when the code breaks what `contract.json` promised, or when a compatible change was not saved there.

**Syntax**

```python
assert breaking_changes(promised, current()) == []
assert current() == promised
```

**Example**

```text
Two breaking changes that the test plants, and what it finds
POST /transfers is gone
POST /movements 201: the field balance is gone
```

**Caution:** It compares the description, not the behavior. An operation that keeps its fields and answers a wrong number passes here.

**Learn:** [Testing the Contract](../../modules/m06/testing-the-contract/README.md) · [Documentation](https://fastapi.tiangolo.com/how-to/extending-openapi/)

## Test that holds the lock

Repeats a race without luck: the test locks the row, waits until the request is blocked, and only then lets it go.

**Syntax**

```text
1. Lock the row in the test.
2. Start the request in another thread.
3. Ask PostgreSQL whether it waits.
4. Change the row, commit and read the answer.
```

**Example**

```python
# tests/test_simultaneous.py, shortened
assert first.scalar(text("SELECT quantity " + BALANCE)) == 25
second = pool.submit(shop.post, path, json=body)
wait_for_someone_blocked(first)
first.execute(text("UPDATE balances SET quantity = 5 WHERE quantity = 25"))
```

**Caution:** Do not use a fixed `sleep` to guess the moment. On a slow machine, the test would pass or fail by luck.

**Learn:** [Testing Simultaneous Requests](../../modules/m06/testing-simultaneous-requests/README.md) · [Documentation](https://docs.pytest.org/en/stable/explanation/flaky.html)

## Old rows before a migration

Tests a migration as it runs in the shop: go to an old version, insert rows, go up and count them.

**Syntax**

```python
command.upgrade(alembic, "OLD")
# insert rows
command.upgrade(alembic, "head")
# compare the rows
```

**Example**

```python
# tests/test_migrations.py, shortened
command.upgrade(alembic, version)
with scratch.begin() as connection:
    connection.execute(text(OLD_DATA))
command.upgrade(alembic, "head")
with scratch.connect() as connection:
    assert history(connection) == HISTORY
```

**Caution:** A migration that only passes on empty tables proves little. Real tables have rows that break the new rule.

**Learn:** [Testing Migrations](../../modules/m06/testing-migrations/README.md) · [Documentation](https://alembic.sqlalchemy.org/en/latest/tutorial.html#running-our-first-migration)

## tools/judge.py

Plants one defect at a time in a copy of the project and sees whether the suite notices. It never changes your files.

**Syntax**

```bash
python tools/judge.py
python tools/judge.py "PART OF THE NAME"
```

**Example**

```text
python tools/judge.py "a lock"
caught  the balance is read without a lock
        FAILED tests/test_simultaneous.py::test_a_request_waits_and_then_sees_the_new_balance[/movements-body0]
caught  the state of a reservation is read without a lock
        FAILED tests/test_simultaneous.py::test_a_reservation_is_delivered_once_by_twenty_requests
2 of 2 defects caught.
```

**Caution:** A defect that is caught by the wrong test is not good news. Read the name of the test that failed.

**Learn:** [Judging the Suite](../../modules/m06/judging-the-suite/README.md) · [Documentation](https://docs.pytest.org/en/stable/reference/exit-codes.html)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Access and Security Checks](../access-and-security-checks/README.md) · [Next: Container and Pipeline Commands](../container-and-pipeline-commands/README.md)
