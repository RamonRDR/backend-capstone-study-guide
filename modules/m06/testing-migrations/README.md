# Testing Migrations

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Test a migration with data already in the tables, not only with an empty database

## Prerequisites

[Testing Simultaneous Requests](../testing-simultaneous-requests/README.md), with everything committed.

## Concepts

Your tests run every migration many times, always on empty tables. In the shop it is the opposite: a migration runs once, and the tables are full. The dangerous mistakes live in that difference. An `UPDATE` or a `DELETE` on an empty table does nothing, and a new required column enters without a complaint. The history of Marina is the only copy of what happened, and no later version brings a lost row back.

So the test walks the same way as the shop:

1. Migrate to an **older** version and stop there.
2. Write rows with plain SQL. The models describe today, and these rows are from yesterday.
3. Migrate to the newest version, and compare the rows one by one.

Going back needs the same care. Milestone 0.2 does not know the reason `transfer`, so `downgrade` from 0003 has two honest choices: refuse, or delete history. Ours refuses, and a refusal is a behavior that needs a test too.

## Examples

Complete `tests/test_migrations.py`. The imports and the data go above the test that you already have:

```python
import pytest
from alembic import command
from sqlalchemy import text

from app.database import build_engine

OLD_DATA = """
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'LED lamp E27');
INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North');
INSERT INTO balances VALUES (1, 1, 25);
INSERT INTO movements (product_id, warehouse_id, change, reason)
VALUES (1, 1, 40, 'purchase'), (1, 1, -12, 'sale'), (1, 1, -3, 'correction');
"""


@pytest.fixture
def scratch(empty_url):
    engine = build_engine(empty_url)
    yield engine
    engine.dispose()
```

And this goes below it:

```python
@pytest.mark.parametrize("version", ["0002", "0003"])
def test_the_data_of_an_older_version_survives(alembic, scratch, version):
    command.upgrade(alembic, version)
    with scratch.begin() as connection:
        connection.execute(text(OLD_DATA))
    command.upgrade(alembic, "head")
    with scratch.connect() as connection:
        rows = connection.execute(text("SELECT id, change, reason FROM movements ORDER BY id")).all()
        assert rows == [(1, 40, "purchase"), (2, -12, "sale"), (3, -3, "correction")]
        assert connection.scalar(text("SELECT quantity FROM balances")) == 25
```

Run it, and commit. Then copy the finished file, which adds the way back, and run it too:

```bash
python -m pytest -q tests/test_migrations.py
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_migrations.py tests/
python -m pytest -q tests/test_migrations.py
```

## Expected results

Your tests pass. The finished file also passes, and yet the command ends with an error. Run on Linux with PostgreSQL 17 in Docker and Python 3.13, shortened:

```text
3 passed in 0.86s

6 passed in 1.22s
ResourceWarning: <psycopg.Connection object at 0x7f7f7ab5f6b0> was deleted while still open.
```

In the whole suite, the same warning made an innocent test of `test_service.py` fail, because Python cleans the memory when it wants. The error may appear in another place for you. The cause is a real defect, and it is ours: `migrations/env.py` closes its connection only when the migration works. When a migration is refused, the connection stays open. No test had ever made a migration fail. Repair the last part of `migrations/env.py`:

```python
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=Base.metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()  # also when a migration fails, or its connection stays open
```

Now the six pass and nothing follows them.

## Common errors

Loading the old rows with `app/seed.py`: it writes columns of today, which do not exist in 0002. Comparing only the number of rows: a changed quantity keeps the count. Testing only from the previous version: a shop that skipped one goes through two steps. Editing an old migration to make the test pass: the databases that already ran it do not change.

## Safety

It is tempting to test with a copy of the real database. That copy has the real history and real people, and it ends up on a laptop. Write a few invented rows that have the same shapes. And before a migration with real data, a passing test does not replace a backup.

## Guided activity

Commit the repair. Then plant each mistake, predict which of the six tests fail, run only `tests/test_migrations.py`, and undo it.

1. A cleaning that nobody asked for. In migration 0003, as the first line of `upgrade`. Why does only one of the two versions notice it?

```python
    op.execute("DELETE FROM movements WHERE reason = 'correction'")
```

2. A "helpful" way back. In the same file, as the first line of `downgrade`. What would someone say to defend it?

```python
    op.execute("DELETE FROM movements WHERE reason = 'transfer'")
```

3. A new file, `migrations/versions/0005_lab.py`, with a required column. It works on empty tables:

```python
"""lab: a required column"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("products", sa.Column("unit", sa.String(20), nullable=False))


def downgrade() -> None:
    op.drop_column("products", "unit")
```

Delete the file at the end. Compare with the [answer](../answers/README.md#testing-migrations).

## Summary

Test a migration from an old version with rows in it, compare the rows and not the count, and test the refusal of the way back. A migration that fails is also a path of your code.

## Navigation

[Guide](../../../README.md) · [Previous: Testing Simultaneous Requests](../testing-simultaneous-requests/README.md) · [Next: Judging the Suite](../judging-the-suite/README.md)
