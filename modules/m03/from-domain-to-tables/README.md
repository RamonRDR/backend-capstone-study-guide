# From Domain to Tables

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Turn products, warehouses and movements into tables with clear keys

## Prerequisites

[Reviewing the Design](../../m02/reviewing-the-design/README.md), with the names of your domain written in `docs/domain.md`.

## Concepts

You have names: product, warehouse, balance and movement. Now each one becomes a table. The question that decides most of the design is not "which columns?", but "what makes one row different from every other row?". The answer is the key.

| Table | One row is | Key |
|---|---|---|
| `products` | A kind of thing that Lumen sells | `id`, and `sku` is also unique |
| `warehouses` | A place with its own count | `id`, and `code` is also unique |
| `balances` | One product in one warehouse, now | The pair `product_id` and `warehouse_id` |
| `movements` | One change of a balance | `id` |

Why does a product need an `id` when the `sku` never repeats? People choose the `sku`, and what people choose can be typed wrong. The other tables keep the `id`, which means nothing and never needs a correction. The cost is one more column and one more join. The API will show only the `sku`.

The key of `balances` is the pair, because the same product cannot have two balances in the same place. Movements are the opposite: the same product can be sold twice in the same warehouse, even in the same second, so nothing in the row can be its key and it receives an `id`.

## Examples

Create `app/models.py` in `my-stockhouse`. This file describes the tables to the code. It does not create them:

```python
"""The tables of Stockhouse. The migrations create them; this file only describes them to the code."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Identity, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    sku: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(200))


class Warehouse(Base):
    __tablename__ = "warehouses"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(200))


class Balance(Base):
    """How many units of one product are in one warehouse now."""
    __tablename__ = "balances"

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), primary_key=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), primary_key=True)
    quantity: Mapped[int]


class Movement(Base):
    """One change of a balance. A row is never edited or deleted: a mistake gets a correction."""
    __tablename__ = "movements"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"))
    change: Mapped[int]
    reason: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
```

The new file is also a new layer. In `tests/test_layers.py`, add its line to `FORBIDDEN`, and forbid `app.models` in `settings.py` if you have not done it:

```python
    "models.py": {"fastapi", "app.main", "app.database", "app.settings"},
```

Then ask SQLAlchemy which SQL the description means. It only prints, and touches no database:

```bash
python -c "from sqlalchemy.dialects import postgresql; from sqlalchemy.schema import CreateTable; from app.models import Base; [print(CreateTable(table).compile(dialect=postgresql.dialect())) for table in Base.metadata.sorted_tables]"
python -m pytest -q
```

## Expected results

Four tables, in an order where each one comes after the tables that it needs. This is the part of `balances`, shortened:

```text
CREATE TABLE balances (
	product_id INTEGER NOT NULL, 
	warehouse_id INTEGER NOT NULL, 
	quantity INTEGER NOT NULL, 
	PRIMARY KEY (product_id, warehouse_id), 
	FOREIGN KEY(product_id) REFERENCES products (id), 
	FOREIGN KEY(warehouse_id) REFERENCES warehouses (id)
)
```

Every column has `NOT NULL`, because the type is `Mapped[int]` and not `Mapped[int | None]`. The tests end with `14 passed`, one more than before: the new layer. Your number may be different if you wrote other tests. This was run on Linux with Python 3.13.

## Common errors

One column for each warehouse, such as `north` and `south`: Marina said that a third one may open, and then the table and every query change. A column `warehouse` inside `products`: a product is in two places at once. A date without time zone: two computers may read it as two different moments.

## Safety

Store only what answers a requirement. The name of the customer would be easy to add to a movement, but nobody asked for it. Data that you do not keep cannot leak.

## Guided activity

Decide each case and write one sentence with the reason:

1. A third warehouse, East, opens. What changes in the tables?
2. Someone typed `LAMP-E72` in place of `LAMP-E27`, and the product already has 300 movements. How many rows must be corrected in your design? And if `sku` were the key that `movements` keeps?
3. A colleague gives `balances` its own `id` as the primary key, and changes nothing else. Which wrong data becomes possible?
4. Another colleague wants the pair `product_id` and `created_at` as the key of `movements`. What goes wrong?

Compare with the [answer](../answers/README.md#from-domain-to-tables). For more practice, see [requirements to entities](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m08/requirements-to-entities/README.md).

## Summary

Say what one row is, and the key appears. Give an `id` to what people name, and keep the name unique. Use the pair when the pair is what cannot repeat.

## Navigation

[Guide](../../../README.md) · [Next: Rules in the Database](../rules-in-the-database/README.md)
