# Rules in the Database

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Choose which rules the database must refuse even when the code forgets them

## Prerequisites

[From Domain to Tables](../from-domain-to-tables/README.md), with PostgreSQL running and `app/models.py` in place.

## Concepts

Your code will check that a withdrawal fits the balance. But the data has other doors: a script that someone runs once, a second service, a defect in your next version. A rule that lives only in the code protects one door. A rule in the table, called a constraint, protects all of them.

| Constraint | What it refuses here |
|---|---|
| `NOT NULL` | A product without a name |
| `UNIQUE` | Two products with the same `sku` |
| `FOREIGN KEY` | A balance in a warehouse that does not exist |
| `CHECK` | A balance below zero, or a reason that nobody knows |

These rules look at one row, or at one key. "The balance is the sum of its history" looks at many rows of two tables, and "only a manager corrects" needs to know who is asking. Such rules stay in the code, with tests.

The database does not replace the check of the code. It refuses late and with a technical text, while the code can say how many units are left. A constraint also has a cost: changing it later means changing a table. Put there only what must never be false.

## Examples

Bring the small tool of the milestone, which runs SQL without `psql`:

```bash
cp -r ../backend-capstone-study-guide/stockhouse/0.2/tools tools
python tools/sql.py "CREATE SCHEMA lab"
```

A schema is a separate space for tables inside the same database. `lab` will be yours to break. Open a second terminal in the same folder, with the environment active and the address set, and add the schema to the address, only once. In Bash:

```bash
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dlab"
```

In PowerShell:

```powershell
$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dlab"
```

This guide calls it the lab terminal. There, create the tables from the models and try to break them:

```bash
python -c "from app.database import build_engine; from app.models import Base; from app.settings import load_settings; Base.metadata.create_all(build_engine(load_settings().database_url))"
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('lamp e27', 'LED lamp E27'); INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North')"
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 1, -5)"
```

PostgreSQL accepts all of it, including minus five lamps. Now add the rules to `app/models.py`. Import `CheckConstraint` and `MetaData` from `sqlalchemy`, and change these parts:

```python
class Base(DeclarativeBase):
    # Every constraint gets a name that a later migration and an error message can use.
    metadata = MetaData(naming_convention={
        "pk": "%(table_name)s_pk",
        "uq": "%(table_name)s_%(column_0_name)s_unique",
        "fk": "%(table_name)s_%(column_0_name)s_fk",
        "ck": "%(table_name)s_%(constraint_name)s",
    })

# In Product, below __tablename__:
    __table_args__ = (CheckConstraint("sku ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name="sku_format"),)

# In Balance:
    __table_args__ = (CheckConstraint("quantity >= 0", name="never_negative"),)

# In Movement:
    __table_args__ = (
        CheckConstraint("change <> 0", name="change_something"),
        CheckConstraint("reason IN ('purchase', 'sale', 'correction')", name="known_reason"),
    )
```

In the lab terminal, start the schema again, repeat the long `python -c` command above, and insert correct data followed by wrong data:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"
# repeat the python -c command here
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'LED lamp E27'); INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North')"
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 1, -5)"
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'Again')"
python tools/sql.py "INSERT INTO products (sku) VALUES ('CABLE-10')"
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 99, 5)"
```

## Expected results

The two correct rows enter, and each wrong one is refused by its own rule. Run on Linux with PostgreSQL 17 in Docker:

```text
error: new row for relation "balances" violates check constraint "balances_never_negative"
DETAIL:  Failing row contains (1, 1, -5).
error: duplicate key value violates unique constraint "products_sku_unique"
DETAIL:  Key (sku)=(LAMP-E27) already exists.
error: null value in column "name" of relation "products" violates not-null constraint
DETAIL:  Failing row contains (4, CABLE-10, null).
error: insert or update on table "balances" violates foreign key constraint "balances_warehouse_id_fk"
DETAIL:  Key (warehouse_id)=(99) is not present in table "warehouses".
```

The name of the constraint is the useful part. A program can recognize `products_sku_unique`, and a migration can remove it. The number 4 in the third message may be different for you: a refused row also uses up an `id`, so gaps are normal.

## Common errors

"relation does not exist": you are in the terminal without `lab`, or skipped the `python -c` command. Adding a rule to the models and expecting the table to change: `create_all` creates only what is missing, and never changes a table that exists. Reading the text of the error in the code: it changes with the language of the server, and the name does not.

## Safety

`DROP SCHEMA lab CASCADE` deletes the schema `lab` with everything in it, and nothing outside it. Read the name before you press Enter. The line `DETAIL` shows data of the row, so this error text must never reach a client of the API.

## Guided activity

1. In the lab terminal, predict which of these four the database refuses, and by which constraint. Then run them.

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 0, 'correction')"
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 5, 'gift')"
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('CABLE-10', '')"
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -5, 'purchase')"
```

2. For each one that was accepted, decide: add a constraint, leave it to the code, or ask Marina?
3. Where does each rule belong, in the database or in the code? "A withdrawal takes at most what is available", "a transfer changes both sides or neither", "a warehouse code never repeats".

Compare with the [answer](../answers/README.md#rules-in-the-database), and leave the schema `lab` as it is for the next lesson.

## Summary

Put in the table the rules that must never be false and that one row or one key can answer. Give each one a name. The rest belongs to the code.

## Navigation

[Guide](../../../README.md) · [Previous: From Domain to Tables](../from-domain-to-tables/README.md) · [Next: Balance and History](../balance-and-history/README.md)
