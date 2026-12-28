# Testing with PostgreSQL

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Give each test a clean state in a real PostgreSQL without recreating the database

## Prerequisites

[Testing the Rules](../testing-the-rules/README.md), with `tests/test_lab.py` deleted and everything committed.

## Concepts

Every test needs to know what is in the tables when it begins. Until now, each one received a new schema, ran every migration and deleted it at the end. That is very safe and slow, and each new migration makes every test slower. When a suite is slow, people run it less.

There are three other ways:

| Way | Why it fits or not |
|---|---|
| Run each test in a transaction and undo it | The fastest. But the service opens its own transactions, and two simultaneous requests only see data that was committed |
| SQLite in memory | No server. But the locks and part of the SQL would be others, and those are what we need to prove |
| Migrate once, and empty the tables before each test | The same PostgreSQL and real commits. Someone must remember every table |

The last one fits. The cleaning happens **before** the test, not after. Each test prepares its own ground, and does not trust that the previous one left it in order.

## Examples

Copy the finished `conftest.py`, and `test_database.py` without the two tests of migrations:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/conftest.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_database.py tests/
```

These are the two parts that matter. `scope="session"` runs the first one once for the whole run:

```python
@pytest.fixture(scope="session")
def url() -> Iterator[str]:
    """The tables, created by the migrations only once."""
    with new_schema(SCHEMA) as url, pytest.MonkeyPatch.context() as patch:
        patch.setenv(DATABASE_URL, url)
        command.upgrade(Config(CONFIG), "head")
        yield url


@pytest.fixture
def engine(shared_engine: Engine) -> Engine:
    names = ", ".join(table.name for table in Base.metadata.sorted_tables)
    with shared_engine.begin() as connection:
        connection.execute(text(f"TRUNCATE {names} RESTART IDENTITY"))
    return shared_engine
```

Two tests used the old names. In `tests/test_access.py`, the last argument of `test_the_command_adds_and_disables` changes from `alembic` to `url`. In `tests/test_limits.py`, the test of a defect of the service receives `(shop, url, monkeypatch)` and uses `Settings(url)`.

The migrations are the exception: they need a schema without tables. Create `tests/test_migrations.py`. The other old test, going down and up again, returns there in [Testing Migrations](../testing-migrations/README.md):

```python
"""The migrations with data already in the tables, which is how they run in the shop."""
from alembic import command


def test_the_migrations_and_the_models_agree(alembic):
    command.upgrade(alembic, "head")
    command.check(alembic)
```

## Expected results

Before and after, on the same machine, with Linux and PostgreSQL 17 in Docker:

```text
151 passed in 28.28s
150 passed in 12.63s
```

In several runs, the old suite took from 25 to 28 s and the new one from 12 to 14 s. In two neighboring tests you can see why. The first one pays for the migrations, and the second one only for the cleaning and the sample data:

```text
0.23s setup    tests/test_stock.py::test_the_last_unit_can_be_sold
0.03s setup    tests/test_stock.py::test_a_refused_sale_changes_nothing
```

## Common errors

Writing the names of the tables by hand: the next table is forgotten, so the list comes from the models. A test that needs the rows of the previous one: it passes in the full run and fails alone. `TRUNCATE` while a request is still open: it needs the tables only for itself and waits, so a test that leaves a connection open can stop the suite.

## Safety

`TRUNCATE` deletes every row of the tables that it names, without asking. It is safe here only because the address has the schema `stockhouse_tests` in it. Never write such a fixture with the plain address of a database: one day the variable will point to real data.

## Guided activity

Break the new fixture and predict each result before the run. Undo each change.

1. A table that nobody cleans: add `if table.name != "request_keys"` inside the `join`, after `sorted_tables`. Run the whole suite. Then run only `python -m pytest -q -k key_belongs`.
2. The same with `"movements"`.
3. Remove `RESTART IDENTITY`. What does the result say about your tests?
4. Run the suite in two terminals at the same time. Then give one of them a schema of its own, with one of the lines below, and repeat. The first line is for Bash, and the second one for PowerShell. Close that terminal at the end.

```bash
export STOCKHOUSE_TEST_SCHEMA=stockhouse_second
```

```powershell
$env:STOCKHOUSE_TEST_SCHEMA = "stockhouse_second"
```

5. Write `docs/decisions/0007-one-database-for-the-suite.md` with the options, the reason and the price, and add it to the list.

Compare with the [answer](../answers/README.md#testing-with-postgresql). The same subject with SQLite is in [database tests](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m07/database-tests/README.md).

## Summary

Prepare the expensive part once and clean the cheap part before each test. Keep the real PostgreSQL, take the list of tables from the models, and give each run a schema of its own.

## Navigation

[Guide](../../../README.md) · [Previous: Testing the Rules](../testing-the-rules/README.md) · [Next: Testing the Contract](../testing-the-contract/README.md)
