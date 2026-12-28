# Table Change without Data Loss: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

The two migrations are two deliveries. They are together here only so that the checker can walk the whole path. The contract of the API did not change, so `contract.json` stays as it is.

[`app/models.py`](../../../practice/m09/table-change-without-data-loss/answer/app/models.py)

```diff
@@ -84,4 +84,13 @@
 
 
+class Order(Base):
+    """The number of an order of a customer, written in one way: no spaces around it, and capital letters."""
+    __tablename__ = "orders"
+    __table_args__ = (CheckConstraint("number = upper(btrim(number)) AND number <> ''", name="one_way_to_write"),)
+
+    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
+    number: Mapped[str] = mapped_column(String(40), unique=True)
+
+
 class Reservation(Base):
     """Units set aside. While it is open, they stay in the balance and are not available."""
@@ -98,5 +107,5 @@
     warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"))
     quantity: Mapped[int]
-    reference: Mapped[str] = mapped_column(String(40))
+    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
     state: Mapped[str] = mapped_column(String(20), server_default="open")
     created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
```

[`app/stock.py`](../../../practice/m09/table-change-without-data-loss/answer/app/stock.py)

```diff
@@ -10,5 +10,5 @@
 from app.catalog import product_id, warehouse_id
 from app.database import transaction
-from app.models import Balance, Movement, Product, RequestKey, Reservation, Warehouse
+from app.models import Balance, Movement, Order, Product, RequestKey, Reservation, Warehouse
 
 
@@ -83,4 +83,11 @@
 
 
+def order_of(session: Session, reference: str) -> tuple[int, str]:
+    """The id and the number of the order that someone typed. PostgreSQL applies the rule, as in the migrations."""
+    number = func.coalesce(func.nullif(func.upper(func.btrim(reference)), ""), "NO-NUMBER")
+    session.execute(insert(Order).values(number=number).on_conflict_do_nothing())
+    return session.execute(select(Order.id, Order.number).where(Order.number == number)).one()
+
+
 def reserve(engine: Engine, person: Person, sku: str, warehouse: str, quantity: int, reference: str,
             key: str | None = None) -> dict:
@@ -92,8 +99,9 @@
         # The balance does not change. The rule only says whether these units could leave.
         rules.balance_after(balance, reserved_units(session, *place.values()), -quantity, sku, warehouse)
+        order, written = order_of(session, reference)
         number = session.scalar(insert(Reservation).values(
-            **place, quantity=quantity, reference=reference, created_by=person.id).returning(Reservation.id))
+            **place, quantity=quantity, order_id=order, created_by=person.id).returning(Reservation.id))
         return {"id": number, "sku": sku, "warehouse": warehouse, "quantity": quantity,
-                "reference": reference, "state": rules.OPEN}
+                "reference": written, "state": rules.OPEN}
 
     with transaction(engine) as session:
@@ -103,5 +111,6 @@
 def read_reservation(session: Session, number: int, lock: bool = False) -> dict:
     query = (select(Reservation.id, Product.sku, Warehouse.code.label("warehouse"), Reservation.quantity,
-                    Reservation.reference, Reservation.state)
+                    Order.number.label("reference"), Reservation.state)
+             .join(Order, Order.id == Reservation.order_id)
              .join(Product, Product.id == Reservation.product_id)
              .join(Warehouse, Warehouse.id == Reservation.warehouse_id)
```

[`migrations/versions/0005_orders_expand.py`](../../../practice/m09/table-change-without-data-loss/answer/migrations/versions/0005_orders_expand.py)

```python
"""expand: an order gets a table, and both versions can write"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

# Until the next step, each version finds the column that it knows. The database translates, not the services.
TRANSLATE = """
CREATE FUNCTION reservation_order() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE wanted text := coalesce(nullif(upper(btrim(NEW.reference)), ''), 'NO-NUMBER');
BEGIN
    IF NEW.order_id IS NULL THEN  -- version 1.0 wrote it
        INSERT INTO orders (number) VALUES (wanted) ON CONFLICT DO NOTHING;
        SELECT id INTO NEW.order_id FROM orders WHERE number = wanted;
    ELSIF NEW.reference IS NULL THEN  -- the new version wrote it
        SELECT number INTO NEW.reference FROM orders WHERE id = NEW.order_id;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER reservations_translate BEFORE INSERT ON reservations FOR EACH ROW EXECUTE FUNCTION reservation_order();
"""


def upgrade() -> None:
    op.execute("SET LOCAL lock_timeout = '5s'")  # give up and try later, in place of making the whole shop wait
    op.create_table(
        "orders",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("number", sa.String(40), nullable=False),
        sa.PrimaryKeyConstraint("id", name="orders_pk"),
        sa.UniqueConstraint("number", name="orders_number_unique"),
        sa.CheckConstraint("number = upper(btrim(number)) AND number <> ''", name=op.f("orders_one_way_to_write")),
    )
    op.add_column("reservations", sa.Column("order_id", sa.Integer(), nullable=True))
    # The trigger enters in the same transaction as the copy, so no reservation can arrive between the two.
    op.execute(TRANSLATE)
    op.execute("""
        INSERT INTO orders (number)
        SELECT DISTINCT coalesce(nullif(upper(btrim(reference)), ''), 'NO-NUMBER') AS number FROM reservations ORDER BY number
    """)
    op.execute("""
        UPDATE reservations SET order_id = orders.id FROM orders
        WHERE orders.number = coalesce(nullif(upper(btrim(reference)), ''), 'NO-NUMBER')
    """)
    op.create_foreign_key("reservations_order_id_fk", "reservations", "orders", ["order_id"], ["id"])


def downgrade() -> None:
    """Nothing is lost: the column "reference" was never touched, and the new version filled it too."""
    op.execute("DROP TRIGGER reservations_translate ON reservations")
    op.execute("DROP FUNCTION reservation_order()")
    op.drop_column("reservations", "order_id")
    op.drop_table("orders")
```

[`migrations/versions/0006_orders_contract.py`](../../../practice/m09/table-change-without-data-loss/answer/migrations/versions/0006_orders_contract.py)

```python
"""contract: the reservations keep only the order. Run it in a later delivery, when no 1.0 is running."""
import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None

# A copy of the one in 0005, for the way back. A migration does not import another one, so that both can grow old alone.
TRANSLATE = """
CREATE FUNCTION reservation_order() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE wanted text := coalesce(nullif(upper(btrim(NEW.reference)), ''), 'NO-NUMBER');
BEGIN
    IF NEW.order_id IS NULL THEN  -- version 1.0 wrote it
        INSERT INTO orders (number) VALUES (wanted) ON CONFLICT DO NOTHING;
        SELECT id INTO NEW.order_id FROM orders WHERE number = wanted;
    ELSIF NEW.reference IS NULL THEN  -- the new version wrote it
        SELECT number INTO NEW.reference FROM orders WHERE id = NEW.order_id;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER reservations_translate BEFORE INSERT ON reservations FOR EACH ROW EXECUTE FUNCTION reservation_order();
"""

WRONG = """
SELECT count(*) FROM reservations LEFT JOIN orders ON orders.id = order_id
WHERE number IS DISTINCT FROM coalesce(nullif(upper(btrim(reference)), ''), 'NO-NUMBER')
"""


def upgrade() -> None:
    """Look first, with the table closed, and remove only what is proved to exist in the other place."""
    op.execute("SET LOCAL lock_timeout = '5s'")
    op.execute("LOCK TABLE reservations IN ACCESS EXCLUSIVE MODE")
    wrong = op.get_bind().scalar(sa.text(WRONG))
    if wrong:
        raise RuntimeError(f"{wrong} reservations do not agree with their order. Nothing was removed.")
    op.execute("DROP TRIGGER reservations_translate ON reservations")
    op.execute("DROP FUNCTION reservation_order()")
    op.alter_column("reservations", "order_id", nullable=False)
    op.drop_column("reservations", "reference")


def downgrade() -> None:
    """The column returns with the number of the order. How each person had typed it is lost for ever."""
    op.execute("SET LOCAL lock_timeout = '5s'")
    op.add_column("reservations", sa.Column("reference", sa.String(40), nullable=True))
    op.execute("UPDATE reservations SET reference = orders.number FROM orders WHERE orders.id = order_id")
    op.alter_column("reservations", "reference", nullable=False)
    op.alter_column("reservations", "order_id", nullable=True)
    op.execute(TRANSLATE)
```

## Verification

Run on Linux with PostgreSQL 17 in Docker. After `0005`, with the old text between brackets so that the spaces are visible:

```text
id  reference    number
1   [ORDER-7]    ORDER-7
2   [ order-7 ]  ORDER-7
3   [Order-7]    ORDER-7
4   [ORDER-8]    ORDER-8
5   [   ]        NO-NUMBER
6   []           NO-NUMBER
7   [blue bag]   BLUE BAG
(7 rows)
```

Then one link was emptied by hand, and the last step was tried:

```text
python tools/sql.py "UPDATE reservations SET order_id = NULL WHERE id = 4"
UPDATE 1
python -m alembic upgrade 0006
RuntimeError: 1 reservations do not agree with their order. Nothing was removed.
python -m alembic current
0005
```

With 100,000 more reservations, `0005` took 1.4 seconds and `0006` took 0.6 on this machine, with the start of Alembic included. Measure with a copy of your data before you choose the hour. The checker and the suite:

```text
m09/table-change-without-data-loss: 0 problem(s).
0 breaking change(s).
204 passed in 16.22s
```

## Decisions

The plan, which is the real product of this project:

| Moment | Do | Continue when | Way back |
|---|---|---|---|
| Day 1 | A copy of the data, and then `python -m alembic upgrade 0005`, with 1.0 selling | 1.0 made a reservation, and it has an order | `downgrade 0004` loses nothing |
| Day 1 | Start the new version | A reservation of the new version appears in 1.0 | Start 1.0 again |
| A week later | Another copy, and then `python -m alembic upgrade 0006` | It did not refuse, and `/ready` answers 200 | `downgrade 0005` gives the numbers back, and never the original texts |

- **`0006` must not be in the first image.** The service `migrate` of `compose.yaml` runs `upgrade head`. If both files are there, the first day removes the column under version 1.0. Keep the second one in a branch until its week arrives.
- **A trigger, for a limited time.** It is code that nobody sees when reading the service, which is a good reason to avoid it as a habit. Here it replaces a whole version in the middle, and `0006` removes it. A trigger without a date to leave would be a bad decision.
- **The trigger and the copy enter in the same transaction.** The table is closed meanwhile, so no reservation can arrive between them. In two transactions, with the copy first, 1.0 could write a reservation that nobody copies.
- **The last step compares, and does not only count empty links.** Someone may correct a `reference` by hand with SQL during the week. The trigger looks only at insertions, so that link would be wrong and not empty.
- **`NO-NUMBER` is a real order.** The other option was to allow a reservation without an order, and then every query of the future has one more case. Marina can see them in one place and correct them.

## What was left out

The day itself, a route for orders, and the correction of texts such as `BLUE BAG`. A migration that guesses which order is "the blue bag" would invent data. Give Marina the list, which has one line today, and let a person decide.

There is one loss, and it is accepted: after `0006`, nobody can know that someone typed `" order-7 "` with a space. If the exact text has value as evidence, copy it to another table before that step.

## Extensions

1. Divide it in three. The migration creates the table, the column and the trigger, and is fast. The foreign key enters as `NOT VALID`, and is validated later without stopping the writes. Then a command, outside the migration, fills in some thousands of rows at a time, each group in its own transaction, and can be stopped and started again because it looks for `order_id IS NULL`. The last step does not change: its comparison is what proves that the command finished.
2. `PUT /orders/{number}/pickup-day`, with one date, in a new column `orders.pickup_day` that may be empty. It refuses `NO-NUMBER`, because that order belongs to many customers and has no day. The column is simple now, and that is what the change was for.

---

[Guide](../../../README.md) · [Back to the project](../README.md)
