# Changing a Table in Use

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Change a table in steps that the old and the new version of the service accept

## Prerequisites

[Indexes with Evidence](../indexes-with-evidence/README.md), with migration 0002 applied in the first terminal.

## Concepts

Imagine that Lumen wants the column `products.name` to be called `label`. One `RENAME` takes an instant. But the database and the service do not change at the same instant: for some seconds or hours, the old version works with the new table. If the new version fails and you go back, it happens again.

The way out is to have both columns for a while, with one version in the middle:

- **Version A** is the current one. It knows only `name`.
- **Version B** writes both columns. It reads `label`, and uses `name` when `label` is empty.
- **Version C** knows only `label`.

The table changes in three steps, each one a migration:

1. **Expand:** add `label`, which may be empty. Version A does not notice. Then start B in place of A.
2. **Move:** when no A is running, copy `name` to `label` where it is missing, make `label` required and `name` optional. Then start C in place of B.
3. **Contract:** when no B is running, remove `name`.

At each moment two neighbour versions work, so you can always go back one. The cost is real: three migrations and an extra version for one name. If the service can stop for a minute, as Marina's can, a simple rename with the service stopped is an honest choice.

## Examples

Stockhouse keeps `name`, so do this in a copy. From `my-stockhouse`, create the copy beside it. This works in Bash and in PowerShell:

```bash
cp -r ../my-stockhouse ../my-stockhouse-next
```

In the copy, version B gets one more line in `Product`, below `name`:

```python
    label: Mapped[str | None] = mapped_column(String(200))
```

And one migration, `migrations/versions/0003_product_label.py`:

```python
"""expand: products get a label beside the name"""
import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("products", sa.Column("label", sa.String(200), nullable=True))


def downgrade() -> None:
    op.drop_column("products", "label")
```

In the lab terminal, still in `my-stockhouse`, prepare the tables, try the direct way and undo it. The long command asks the same question as `/ready`:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"
python -m alembic upgrade head
python -m app.seed
python tools/sql.py "ALTER TABLE products RENAME COLUMN name TO label"
python -c "from app.database import build_engine, database_state; from app.settings import load_settings; print(database_state(build_engine(load_settings().database_url)))"
python tools/sql.py "ALTER TABLE products RENAME COLUMN label TO name"
```

Now expand. Run the long command in both folders after the migration, and then add a product as the old version does:

```bash
cd ../my-stockhouse-next
python -m alembic upgrade head
# repeat the python -c command here, for version B
cd ../my-stockhouse
# repeat the python -c command here, for version A
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('PLUG-3', 'Plug, 3 pins')"
python tools/sql.py "SELECT sku, name, label FROM products ORDER BY sku"
```

## Expected results

After the direct rename, version A answers `database not migrated`: the service would stop being ready. After the expand step, both folders answer `ready`, and the old version can still write:

```text
sku       name              label
CABLE-10  Cable, 10 metres
LAMP-E27  LED lamp E27
PLUG-3    Plug, 3 pins
SWITCH-1  Single switch
(4 rows)
```

`PLUG-3` shows why the copy of the data waits until A is gone: while A runs, new rows arrive without `label`. This was run on Linux with PostgreSQL 17 in Docker.

## Common errors

Putting the three steps in one migration: it is a rename again, only longer. "Can't locate revision identified by '0003'": you ran Alembic in the old folder, which does not have that file. Letting `--autogenerate` write the change: it sees a column that left and another that arrived, not a new name, and the data would be lost.

## Safety

Almost every `ALTER TABLE` needs the table for itself for a moment. If a long query is using it, the change waits, and everyone who arrives later waits behind it. `SET lock_timeout = '2s'` before the change makes it give up, and you try again later. Removing the column is the step that `downgrade` cannot undo: it can create `name` again, but empty.

## Guided activity

1. Complete the table by prediction: can each version insert a product after each step?

| After | A inserts | B inserts | C inserts |
|---|---|---|---|
| Expand | | | |
| Move | | | |
| Contract | | | |

2. Write the SQL of the move and contract steps, and run them in the lab. After each of the three steps, act as each version with these commands and correct your table:

```bash
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('A-1', 'x'); ROLLBACK"
python tools/sql.py "INSERT INTO products (sku, name, label) VALUES ('B-1', 'x', 'x'); ROLLBACK"
python tools/sql.py "INSERT INTO products (sku, label) VALUES ('C-1', 'x'); ROLLBACK"
```

3. After the move step, run the long command in `my-stockhouse`. Does its answer agree with your table? What does that say about `/ready`?
4. Clean up and close the milestone. Delete the folder `my-stockhouse-next` and the file `many-movements.sql`, and check your project in the first terminal, with the service running:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE"
python -m pytest -q
python ../backend-capstone-study-guide/practice/check.py 0.2
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.2/migrations migrations
```

Compare with the [answer](../answers/README.md#changing-a-table-in-use). For another example, see [data evolution](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m05/data-evolution/README.md).

## Summary

Expand, move, contract. Each step accepts the version that leaves and the one that arrives, and nothing is removed while someone still uses it. Your Stockhouse is now at milestone 0.2.

## Navigation

[Guide](../../../README.md) · [Previous: Indexes with Evidence](../indexes-with-evidence/README.md)
