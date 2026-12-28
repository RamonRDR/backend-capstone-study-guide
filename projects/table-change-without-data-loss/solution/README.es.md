# Table Change without Data Loss: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

Las dos migraciones son dos entregas. Están juntas aquí solo para que el verificador recorra todo el camino. El contrato de la API no cambió, así que `contract.json` queda como está.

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

## Verificación

Ejecutado en Linux con PostgreSQL 17 en Docker. Después de `0005`, con el texto antiguo entre corchetes para que se vean los espacios:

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

Después se vació un enlace a mano, y se intentó el último paso:

```text
python tools/sql.py "UPDATE reservations SET order_id = NULL WHERE id = 4"
UPDATE 1
python -m alembic upgrade 0006
RuntimeError: 1 reservations do not agree with their order. Nothing was removed.
python -m alembic current
0005
```

Con 100.000 reservas más, `0005` tardó 1,4 segundos y `0006` tardó 0,6 en esta máquina, con el inicio de Alembic incluido. Mide con una copia de tus datos antes de elegir la hora. El verificador y la suite:

```text
m09/table-change-without-data-loss: 0 problem(s).
0 breaking change(s).
204 passed in 16.22s
```

## Decisiones

El plan, que es el verdadero producto de este proyecto:

| Momento | Haz | Continúa cuando | Vuelta |
|---|---|---|---|
| Día 1 | Una copia de los datos y después `python -m alembic upgrade 0005`, con 1.0 vendiendo | 1.0 hizo una reserva, y tiene un pedido | `downgrade 0004` no pierde nada |
| Día 1 | Inicia la versión nueva | Una reserva de la versión nueva aparece en 1.0 | Inicia 1.0 de nuevo |
| Una semana después | Otra copia y después `python -m alembic upgrade 0006` | No rechazó, y `/ready` responde 200 | `downgrade 0005` devuelve los números, y nunca los textos originales |

- **`0006` no puede estar en la primera imagen.** El servicio `migrate` de `compose.yaml` ejecuta `upgrade head`. Si los dos archivos están ahí, el primer día elimina la columna debajo de la versión 1.0. Guarda el segundo en una rama hasta que llegue su semana.
- **Un disparador, por tiempo limitado.** Es código que nadie ve al leer el servicio, y eso es una buena razón para evitarlo como hábito. Aquí reemplaza una versión intermedia entera, y `0006` lo elimina. Un disparador sin fecha de salida sería una mala decisión.
- **El disparador y la copia entran en la misma transacción.** La tabla queda cerrada mientras tanto, así que ninguna reserva llega entre los dos. En dos transacciones, con la copia primero, 1.0 podría escribir una reserva que nadie copia.
- **El último paso compara, y no solo cuenta enlaces vacíos.** Alguien puede corregir una `reference` a mano con SQL durante la semana. El disparador solo mira inserciones, así que ese enlace estaría mal, y no vacío.
- **`NO-NUMBER` es un pedido de verdad.** La otra opción era permitir una reserva sin pedido, y entonces cada consulta del futuro tiene un caso más. Marina puede verlas en un solo lugar y corregirlas.

## Lo que quedó fuera

El propio día, una ruta para pedidos y la corrección de textos como `BLUE BAG`. Una migración que adivina qué pedido es "la bolsa azul" inventaría datos. Entrega la lista a Marina, que hoy tiene una línea, y deja que una persona decida.

Hay una pérdida, y se acepta: después de `0006`, nadie puede saber que alguien escribió `" order-7 "` con un espacio. Si el texto exacto tiene valor como evidencia, cópialo a otra tabla antes de ese paso.

## Extensiones

1. Divídelo en tres. La migración crea la tabla, la columna y el disparador, y es rápida. La clave foránea entra como `NOT VALID` y se valida después, sin detener las escrituras. Luego un comando, fuera de la migración, llena algunos miles de filas a la vez, cada grupo en su transacción, y puede detenerse e iniciarse otra vez porque busca `order_id IS NULL`. El último paso no cambia: su comparación es lo que demuestra que el comando terminó.
2. `PUT /orders/{number}/pickup-day`, con una fecha, en una columna nueva `orders.pickup_day` que puede quedar vacía. Rechaza `NO-NUMBER`, porque ese pedido es de muchos clientes y no tiene un día. La columna ahora es simple, y para eso fue el cambio.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)
