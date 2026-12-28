# Low Stock Report: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

The right table: `PLUG-3` has 5 available and misses 5, `FUSE-16` has 0 and misses 6, and `CLAMP-2` has 7 and misses 1. `TAPE-5` has 5, exactly its minimum, and `BULB-9` has no minimum, so both stay out. As in the first project, `contract.json` is generated and not shown: run `python tools/contract.py save`.

[`app/catalog.py`](../../../practice/m09/low-stock-report/answer/app/catalog.py)

```diff
@@ -1,6 +1,7 @@
 """Products and warehouses: record them, find them and list them."""
-from sqlalchemy import Engine, func, select
+from sqlalchemy import Engine, func, select, update
 from sqlalchemy.dialects.postgresql import insert
 from sqlalchemy.orm import Session
+from sqlalchemy.sql import ColumnElement
 
 from app.database import transaction
@@ -46,11 +47,37 @@
 
 
-def list_products(engine: Engine, after: str | None, limit: int) -> dict:
-    """Each product with its units in all the warehouses: the list that helps to decide what to buy."""
+def set_minimum(engine: Engine, sku: str, minimum: int) -> dict:
+    with transaction(engine) as session:
+        if session.scalar(update(Product).where(Product.sku == sku).values(minimum=minimum).returning(Product.id)) is None:
+            raise NotFound(f"There is no product {sku}.")
+    return {"sku": sku, "minimum": minimum}
+
+
+def product_units() -> tuple[ColumnElement[int], ColumnElement[int]]:
+    """The quantity and the available units of a product in all the warehouses.
+
+    Two separate sums: joining balances and reservations would repeat each balance once for each reservation.
+    """
     quantity = select(func.sum(Balance.quantity)).where(Balance.product_id == Product.id).scalar_subquery()
     reserved = select(func.sum(Reservation.quantity)).where(
         Reservation.product_id == Product.id, Reservation.state == OPEN).scalar_subquery()
-    query = select(Product.sku, Product.name, func.coalesce(quantity, 0).label("quantity"),
-                   (func.coalesce(quantity, 0) - func.coalesce(reserved, 0)).label("available"))
+    return func.coalesce(quantity, 0), func.coalesce(quantity, 0) - func.coalesce(reserved, 0)
+
+
+def list_products(engine: Engine, after: str | None, limit: int) -> dict:
+    """Each product with its units in all the warehouses."""
+    quantity, available = product_units()
+    query = select(Product.sku, Product.name, quantity.label("quantity"), available.label("available"))
+    if after is not None:
+        query = query.where(Product.sku > after)
+    with transaction(engine) as session:
+        return page(session.execute(query.order_by(Product.sku).limit(limit + 1)).all(), limit, "sku")
+
+
+def list_low_stock(engine: Engine, after: str | None, limit: int) -> dict:
+    """The products with less than their minimum, and how many units are missing."""
+    available = product_units()[1]
+    query = select(Product.sku, Product.name, available.label("available"), Product.minimum,
+                   (Product.minimum - available).label("missing")).where(available < Product.minimum)
     if after is not None:
         query = query.where(Product.sku > after)
```

[`app/models.py`](../../../practice/m09/low-stock-report/answer/app/models.py)

```diff
@@ -41,9 +41,13 @@
 class Product(Base):
     __tablename__ = "products"
-    __table_args__ = (CheckConstraint("sku ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name="sku_format"),)
+    __table_args__ = (
+        CheckConstraint("sku ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name="sku_format"),
+        CheckConstraint("minimum >= 0", name="minimum_not_negative"),
+    )
 
     id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
     sku: Mapped[str] = mapped_column(String(40), unique=True)
     name: Mapped[str] = mapped_column(String(200))
+    minimum: Mapped[int] = mapped_column(server_default=text("0"))  # 0 means that nobody asked for a warning
 
 
```

[`app/routes.py`](../../../practice/m09/low-stock-report/answer/app/routes.py)

```diff
@@ -87,4 +87,16 @@
 
 
+@private.put("/products/{sku}/minimum", response_model=schemas.ProductMinimum, responses=refusals(403, 404, 422),
+             dependencies=MANAGERS)
+def set_minimum(sku: SkuInPath, body: schemas.Minimum, database: Database) -> dict:
+    return catalog.set_minimum(database, sku, body.minimum)
+
+
+@private.get("/reports/low-stock", response_model=schemas.LowStockPage, responses=refusals(422))
+def list_low_stock(database: Database, after: schemas.Sku | None = None, limit: Limit = 50) -> dict:
+    """What to buy: the products with fewer available units than their minimum, in the order of the codes."""
+    return catalog.list_low_stock(database, after, limit)
+
+
 @private.get("/products/{sku}/balances", response_model=schemas.Balances, responses=refusals(404, 422))
 def list_balances(sku: SkuInPath, database: Database) -> dict:
```

[`app/schemas.py`](../../../practice/m09/low-stock-report/answer/app/schemas.py)

```diff
@@ -42,4 +42,13 @@
     sku: str
     name: str
+
+
+class Minimum(Body):
+    minimum: Annotated[int, Field(ge=0, le=MOST, description="0 turns the warning off.")]
+
+
+class ProductMinimum(BaseModel):
+    sku: str
+    minimum: int
 
 
@@ -112,4 +121,15 @@
 
 
+class LowStockLine(Product):
+    available: int
+    minimum: int
+    missing: int
+
+
+class LowStockPage(BaseModel):
+    items: list[LowStockLine]
+    next: str | None
+
+
 class BalanceLine(BaseModel):
     warehouse: str
```

[`migrations/versions/0005_minimum_of_a_product.py`](../../../practice/m09/low-stock-report/answer/migrations/versions/0005_minimum_of_a_product.py)

```python
"""the minimum of a product"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # The default fills the old rows, and lets version 1.0 add products while it still runs.
    op.add_column("products", sa.Column("minimum", sa.Integer(), server_default=sa.text("0"), nullable=False))
    op.create_check_constraint(op.f("products_minimum_not_negative"), "products", "minimum >= 0")


def downgrade() -> None:
    """It forgets every minimum. With real data, keep a copy first."""
    op.drop_column("products", "minimum")
```

[`queries/what-to-buy.sql`](../../../practice/m09/low-stock-report/answer/queries/what-to-buy.sql)

```diff
@@ -1,10 +1,12 @@
--- What must be bought? The first version of a colleague, with defects on purpose.
--- It needs the column products.minimum, which does not exist yet.
-SELECT p.sku, sum(b.quantity) - sum(r.quantity) AS available, p.minimum,
-       p.minimum - (sum(b.quantity) - sum(r.quantity)) AS missing
-FROM products AS p
-JOIN balances AS b ON b.product_id = p.id
-JOIN reservations AS r ON r.product_id = p.id
-GROUP BY p.id
-HAVING sum(b.quantity) - sum(r.quantity) <= p.minimum
-ORDER BY p.sku;
+-- What must be bought? The products with fewer available units than their minimum, in all the warehouses together.
+-- Each table is added up alone, before the join. A product without any balance has 0.
+SELECT sku, available, minimum, minimum - available AS missing
+FROM (
+    SELECT p.sku, p.minimum, coalesce(b.units, 0) - coalesce(r.units, 0) AS available
+    FROM products AS p
+    LEFT JOIN (SELECT product_id, sum(quantity) AS units FROM balances GROUP BY product_id) AS b ON b.product_id = p.id
+    LEFT JOIN (SELECT product_id, sum(quantity) AS units FROM reservations WHERE state = 'open' GROUP BY product_id) AS r
+        ON r.product_id = p.id
+) AS counted
+WHERE available < minimum
+ORDER BY sku;
```

[`tests/test_access.py`](../../../practice/m09/low-stock-report/answer/tests/test_access.py)

```diff
@@ -39,5 +39,5 @@
             assert {"401", "503"} <= set(operation["responses"])
             closed += 1
-    assert closed == 12
+    assert closed == 14
 
 
```

[`tests/test_low_stock.py`](../../../practice/m09/low-stock-report/answer/tests/test_low_stock.py)

```python
"""What to buy, compared with the table that was filled in by hand."""
from pathlib import Path

import pytest
from sqlalchemy import text

QUERY = (Path(__file__).resolve().parents[1] / "queries/what-to-buy.sql").read_text(encoding="utf-8")
PRODUCTS = {
    # product: units in North, units in South, set aside and still open, set aside and released, minimum
    "PLUG-3": (4, 3, [2], [], 10),
    "FUSE-16": (0, 0, [], [], 6),
    "TAPE-5": (8, 0, [2, 1], [3], 5),
    "BULB-9": (10, 0, [4], [], 0),
    "CLAMP-2": (5, 5, [1, 2], [], 8),
}
# product, available, minimum, missing
BY_HAND = [("CLAMP-2", 7, 8, 1), ("FUSE-16", 0, 6, 6), ("PLUG-3", 5, 10, 5)]


@pytest.fixture
def shelves(shop):
    for sku, (north, south, kept, released, minimum) in PRODUCTS.items():
        assert shop.post("/products", json={"sku": sku, "name": "Product " + sku}).status_code == 201
        for warehouse, units in (("NORTH", north), ("SOUTH", south)):
            if units:
                shop.post("/movements", json={"sku": sku, "warehouse": warehouse, "reason": "purchase", "quantity": units})
        for units in kept + released:
            body = {"sku": sku, "warehouse": "NORTH", "quantity": units, "reference": "ORDER-7"}
            number = shop.post("/reservations", json=body).json()["id"]
            if units in released:
                shop.post(f"/reservations/{number}/release")
        assert shop.put(f"/products/{sku}/minimum", json={"minimum": minimum}).status_code == 200
    return shop


def report(shop, **parameters):
    items = shop.get("/reports/low-stock", params=parameters).json()["items"]
    return [(one["sku"], one["available"], one["minimum"], one["missing"]) for one in items]


def test_the_report_agrees_with_the_table_by_hand(shelves):
    assert report(shelves) == BY_HAND


def test_the_query_agrees_with_the_table_by_hand(shelves, session):
    session.rollback()
    assert [tuple(row) for row in session.execute(text(QUERY))] == BY_HAND


def test_buying_what_is_missing_empties_the_report(shelves):
    for sku, _, _, missing in BY_HAND:
        body = {"sku": sku, "warehouse": "SOUTH", "reason": "purchase", "quantity": missing}
        assert shelves.post("/movements", json=body).status_code == 201
    assert report(shelves) == []


def test_only_a_manager_changes_the_minimum(shelves, as_seller):
    response = shelves.put("/products/PLUG-3/minimum", json={"minimum": 0}, headers=as_seller)
    assert response.status_code == 403 and report(shelves) == BY_HAND


@pytest.mark.parametrize(("path", "minimum", "status"), [
    ("/products/PLUG-3/minimum", -1, 422), ("/products/PLUG-3/minimum", "5", 422), ("/products/NOTHING/minimum", 5, 404)])
def test_a_minimum_that_makes_no_sense(shelves, path, minimum, status):
    assert shelves.put(path, json={"minimum": minimum}).status_code == status
```

## Verification

Run on Linux with PostgreSQL 17 in Docker. First the query of the colleague, and then the repaired one, with the same five products:

```text
sku     available  minimum  missing
PLUG-3  3          10       7
(1 rows)
sku      available  minimum  missing
CLAMP-2  7          8        1
FUSE-16  0          6        6
PLUG-3   5          10       5
(3 rows)
```

Each wrong number has an explanation. `PLUG-3` has two balances and one reservation, so the join has two lines, and the 2 set aside are taken away twice: 7 minus 4. `CLAMP-2` has two balances and two reservations, so there are four lines, with 20 units minus 6, and it disappears because 14 looks like enough. `FUSE-16` has no balance, and the `JOIN` drops it.

The checker, the contract and the whole suite:

```text
m09/low-stock-report: 0 problem(s).
0 breaking change(s).
211 passed in 17.53s
```

## Decisions

- **Each table is added up alone.** `sum(DISTINCT ...)` looks like a shortcut, and it gives a wrong result as soon as two reservations have the same quantity. Two sums that never meet cannot multiply each other.
- **One definition of "available" in Python.** `product_units` now serves the list and the report. If the definition changes, for example with reservations that expire, both change together. The SQL file keeps its own, because it exists to disagree when one of them is wrong.
- **0 in place of `NULL`.** An empty minimum would say "nobody decided", which is a real difference. Marina does not need it: in both cases she sees no warning. With 0, no query needs a special case.
- **`PUT` on the minimum, and not a change of the product.** It is one value that is replaced, and sending it twice does no harm. The permission is also simple to say: only a manager.
- **The default stays in the table.** Without it, version 1.0 could not add a product after the migration, and going back would be closed.

## What was left out

A minimum for each warehouse, a history of who changed the minimum, units already ordered from a supplier, and the message that arrives by itself on Monday. The third one matters most: until it exists, whoever ordered on Monday sees the same line on Tuesday and may order again. Write this beside the report.

There is also no index. The report reads every product, and a shop has a few thousand. Measure before adding one, as in [Indexes with Evidence](../../../modules/m03/indexes-with-evidence/README.md).

## Extensions

1. Ask her with two examples: 90 of 100 plugs, or 0 of 5 lamps? The largest `missing` puts the plugs first, with 10 missing, and most people would say lamps. So order by the part that is missing. The page then needs two values to continue, that part and the `sku`, because several products share the same part. A simple `after` with a code would repeat or lose lines.
2. It is a transfer, not a purchase. It needs a minimum for each product in each warehouse, in a table with both keys, and a second report: "move before you buy". Do not put both questions in one list, because the person who buys and the one who drives the truck do different things.
3. Add up the sales of 30 days, divide by 30 and multiply by the days that a delivery takes. It lies when the product had no units for a week, because nobody could buy it, in a season such as December, and after one enormous order. Show it as a suggestion, beside the days without units, and let Marina decide.

---

[Guide](../../../README.md) · [Back to the project](../README.md)
