# Supplier Registry: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

Los proveedores viven junto a productos y almacenes en `app/catalog.py`, porque los tres son el mismo tipo de cosa: un código que nunca se repite y un nombre. Un archivo cambiado no está abajo: `contract.json` se genera, y su diferencia tiene más de 600 líneas. Después de copiar los otros, ejecuta `python tools/contract.py save`. Las líneas nuevas de los tres documentos tampoco se muestran: escríbelas con tus palabras.

[`app/catalog.py`](../../../practice/m09/supplier-registry/answer/app/catalog.py)

```diff
@@ -1,3 +1,3 @@
-"""Products and warehouses: record them, find them and list them."""
+"""Products, warehouses and suppliers: record them, find them and list them."""
 from sqlalchemy import Engine, func, select
 from sqlalchemy.dialects.postgresql import insert
@@ -5,5 +5,5 @@
 
 from app.database import transaction
-from app.models import Balance, Movement, Product, Reservation, User, Warehouse
+from app.models import Balance, Movement, Product, Reservation, Supplier, User, Warehouse
 from app.rules import MANAGER, OPEN, AlreadyExists, NotFound
 
@@ -40,4 +40,20 @@
 
 
+def add_supplier(engine: Engine, code: str, name: str, email: str) -> dict:
+    with transaction(engine) as session:
+        new = insert(Supplier).values(code=code, name=name, email=email).on_conflict_do_nothing(index_elements=["code"])
+        if session.scalar(new.returning(Supplier.id)) is None:
+            raise AlreadyExists(f"There is already a supplier {code}.")
+    return {"code": code, "name": name, "email": email}
+
+
+def find_supplier(engine: Engine, code: str) -> dict:
+    with transaction(engine) as session:
+        found = session.execute(select(Supplier.code, Supplier.name, Supplier.email).where(Supplier.code == code)).one_or_none()
+    if found is None:
+        raise NotFound(f"There is no supplier {code}.")
+    return dict(found._mapping)
+
+
 def page(rows: list, limit: int, position: str) -> dict:
     """Read one row more than asked: when it exists, there is a next page."""
@@ -57,4 +73,12 @@
     with transaction(engine) as session:
         return page(session.execute(query.order_by(Product.sku).limit(limit + 1)).all(), limit, "sku")
+
+
+def list_suppliers(engine: Engine, after: str | None, limit: int) -> dict:
+    query = select(Supplier.code, Supplier.name, Supplier.email)
+    if after is not None:
+        query = query.where(Supplier.code > after)
+    with transaction(engine) as session:
+        return page(session.execute(query.order_by(Supplier.code).limit(limit + 1)).all(), limit, "code")
 
 
```

[`app/models.py`](../../../practice/m09/supplier-registry/answer/app/models.py)

```diff
@@ -54,4 +54,15 @@
     code: Mapped[str] = mapped_column(String(20), unique=True)
     name: Mapped[str] = mapped_column(String(200))
+
+
+class Supplier(Base):
+    """Who sells to Lumen. Two suppliers may share an e-mail, so only the code is unique."""
+    __tablename__ = "suppliers"
+    __table_args__ = (CheckConstraint("code ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name="code_format"),)
+
+    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
+    code: Mapped[str] = mapped_column(String(20), unique=True)
+    name: Mapped[str] = mapped_column(String(200))
+    email: Mapped[str] = mapped_column(String(254))
 
 
```

[`app/routes.py`](../../../practice/m09/supplier-registry/answer/app/routes.py)

```diff
@@ -53,4 +53,5 @@
 Number = Annotated[int, Path(alias="id", ge=1, le=LAST_ID)]
 SkuInPath = Annotated[schemas.Sku, Path()]
+CodeInPath = Annotated[schemas.Code, Path()]
 MANAGERS = [Depends(only_a_manager)]
 public = APIRouter()
@@ -79,4 +80,21 @@
 def add_warehouse(body: schemas.NewWarehouse, database: Database) -> dict:
     return catalog.add_warehouse(database, **body.model_dump())
+
+
+@private.post("/suppliers", status_code=201, response_model=schemas.Supplier, responses=refusals(403, 409, 422),
+              dependencies=MANAGERS)
+def add_supplier(body: schemas.NewSupplier, database: Database) -> dict:
+    return catalog.add_supplier(database, **body.model_dump())
+
+
+@private.get("/suppliers", response_model=schemas.SupplierPage, responses=refusals(422))
+def list_suppliers(database: Database, after: schemas.Code | None = None, limit: Limit = 50) -> dict:
+    """In the order of the codes. Send the value of "next" as "after" to receive the next page."""
+    return catalog.list_suppliers(database, after, limit)
+
+
+@private.get("/suppliers/{code}", response_model=schemas.Supplier, responses=refusals(404, 422))
+def find_supplier(code: CodeInPath, database: Database) -> dict:
+    return catalog.find_supplier(database, code)
 
 
```

[`app/schemas.py`](../../../practice/m09/supplier-registry/answer/app/schemas.py)

```diff
@@ -14,4 +14,6 @@
 Code = Annotated[str, Field(max_length=20, pattern=CODE, examples=["NORTH"])]
 Name = Annotated[str, Field(max_length=200, pattern=TEXT)]
+# One @ with something on each side. Only a message that arrives proves that an address exists.
+Email = Annotated[str, Field(max_length=254, pattern=r"^[^@\s\x00-\x1f\x7f]+@[^@\s\x00-\x1f\x7f]+$", examples=["orders@brightco.example"])]
 Units = Annotated[int, Field(le=MOST, description="At least 1.")]
 Reference = Annotated[str, Field(max_length=40, pattern=TEXT, description="The number of an order, never the name of a person.")]
@@ -52,4 +54,21 @@
     code: str
     name: str
+
+
+class NewSupplier(Body):
+    code: Code
+    name: Name
+    email: Email
+
+
+class Supplier(BaseModel):
+    code: str
+    name: str
+    email: str
+
+
+class SupplierPage(BaseModel):
+    items: list[Supplier]
+    next: str | None
 
 
```

[`migrations/versions/0005_suppliers.py`](../../../practice/m09/supplier-registry/answer/migrations/versions/0005_suppliers.py)

```python
"""suppliers"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "suppliers",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("code", sa.String(20), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.PrimaryKeyConstraint("id", name="suppliers_pk"),
        sa.UniqueConstraint("code", name="suppliers_code_unique"),
        sa.CheckConstraint("code ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name=op.f("suppliers_code_format")),
    )


def downgrade() -> None:
    """It deletes the suppliers. With real data, keep a copy first."""
    op.drop_table("suppliers")
```

[`tests/test_access.py`](../../../practice/m09/supplier-registry/answer/tests/test_access.py)

```diff
@@ -39,5 +39,5 @@
             assert {"401", "503"} <= set(operation["responses"])
             closed += 1
-    assert closed == 12
+    assert closed == 15
 
 
```

[`tests/test_suppliers.py`](../../../practice/m09/supplier-registry/answer/tests/test_suppliers.py)

```diff
@@ -1,4 +1,12 @@
-"""Your tests of the suppliers. Most of them are missing on purpose: write them before the code that they need."""
+"""The suppliers, from the API to the table."""
+import pytest
+from sqlalchemy import text
+from sqlalchemy.exc import IntegrityError
+
 BRIGHT = {"code": "BRIGHT-CO", "name": "Bright and Company", "email": "orders@brightco.example"}
+
+
+def refusal(response):
+    return response.status_code, response.json()["type"].removeprefix("/problems/")
 
 
@@ -6,2 +14,48 @@
     response = shop.post("/suppliers", json=BRIGHT)
     assert (response.status_code, response.json()) == (201, BRIGHT)
+    assert shop.get("/suppliers/BRIGHT-CO").json() == BRIGHT
+
+
+def test_a_seller_reads_and_does_not_add(shop, as_seller):
+    assert refusal(shop.post("/suppliers", json=BRIGHT, headers=as_seller)) == (403, "not-allowed")
+    shop.post("/suppliers", json=BRIGHT)
+    assert shop.get("/suppliers/BRIGHT-CO", headers=as_seller).status_code == 200
+    assert shop.get("/suppliers", headers=as_seller).json() == {"items": [BRIGHT], "next": None}
+
+
+def test_a_repeated_code_is_refused_and_changes_nothing(shop):
+    shop.post("/suppliers", json=BRIGHT)
+    assert refusal(shop.post("/suppliers", json=BRIGHT | {"name": "Another"})) == (409, "already-exists")
+    assert shop.get("/suppliers/BRIGHT-CO").json() == BRIGHT
+
+
+@pytest.mark.parametrize(("change", "field"), [
+    ({"code": "bright"}, "code"), ({"code": "A" * 21}, "code"), ({"name": ""}, "name"), ({"phone": "555"}, "phone"),
+    ({"email": "orders"}, "email"), ({"email": "a@b@c"}, "email"), ({"email": "or ders@brightco.example"}, "email")])
+def test_a_wrong_field_is_named(shop, change, field):
+    response = shop.post("/suppliers", json=BRIGHT | change)
+    assert refusal(response) == (422, "invalid-request")
+    assert [one["field"] for one in response.json()["errors"]] == [field]
+
+
+@pytest.mark.parametrize("limit", [1, 2, 3, 4])
+def test_the_pages_give_each_supplier_once(shop, limit):
+    for code in ("C-3", "A-1", "B-2"):
+        shop.post("/suppliers", json=BRIGHT | {"code": code})
+    seen, after = [], {}
+    for _ in range(4):
+        answer = shop.get("/suppliers", params={"limit": limit} | after).json()
+        seen += [one["code"] for one in answer["items"]]
+        if answer["next"] is None:
+            break
+        after = {"after": answer["next"]}
+    assert answer["next"] is None and seen == ["A-1", "B-2", "C-3"]
+
+
+def test_an_unknown_supplier(shop):
+    assert refusal(shop.get("/suppliers/NOBODY")) == (404, "not-found")
+
+
+def test_the_table_also_protects_the_code(session):
+    with pytest.raises(IntegrityError, match="suppliers_code_format"):
+        session.execute(text("INSERT INTO suppliers (code, name, email) VALUES ('bright co', 'x', 'a@b')"))
```

## Verificación

Ejecutado en Linux con PostgreSQL 17 en Docker. El verificador, el contrato y toda la suite con estos archivos:

```text
m09/supplier-registry: 0 problem(s).
0 breaking change(s).
220 passed in 16.18s
```

Con el mismo código y solo la prueba del inicio, el verificador acepta el servicio y rechaza las pruebas:

```text
- your tests do not notice: the next page never comes
- your tests do not notice: a seller counts as a manager
- your tests do not notice: an unknown field is ignored
m09/supplier-registry: 3 problem(s).
```

A mano, con `call.py`, primero como Marina y después como Ana:

```text
python call.py marina POST /suppliers code=BRIGHT-CO "name=Bright and Company" email=orders@brightco.example
201 {"code":"BRIGHT-CO","name":"Bright and Company","email":"orders@brightco.example"}
python call.py marina POST /suppliers code=BRIGHT-CO "name=Another" email=another@brightco.example
409 {"type":"/problems/already-exists","title":"It already exists","status":409,"detail":"There is already a supplier BRIGHT-CO."}
python call.py ana POST /suppliers code=WIRES "name=Wires" email=sales@wires.example
403 {"type":"/problems/not-allowed","title":"Not allowed","status":403,"detail":"Only a manager may do this."}
python call.py ana GET /suppliers
200 {"items":[{"code":"BRIGHT-CO","name":"Bright and Company","email":"orders@brightco.example"}],"next":null}
```

## Decisiones

- **Solo el código es único.** Un correo único parece natural, y la última frase de Marina lo prohíbe. Una restricción basada en una suposición aparecería meses después, como un rechazo que nadie entiende.
- **Insertar primero y dejar que responda la base de datos.** `ON CONFLICT DO NOTHING` hace que la segunda petición espere a la primera y luego no devuelva ninguna fila, lo que se convierte en un 409. Buscar el código antes funciona en cada prueba con una sola petición, y responde 500 cuando llegan dos juntas.
- **Una regla flexible para el correo.** Un patrón largo rechaza direcciones válidas y aun así acepta otras que no existen. El corto detecta una `@` olvidada y un espacio pegado. Solo un mensaje que llega demuestra el resto. Una biblioteca era la otra opción, y es una dependencia más para un solo campo.
- **El formato del código también está en la tabla, y el del correo no.** El código es el nombre que usarán otras tablas y personas, así que nunca puede estar mal. La regla del correo puede cambiar, y cambiarla no debería exigir una migración.
- **Las rutas entran en el enrutador privado.** Pide un token por sí mismo, así que solo hubo que añadir la regla del gerente.

## Lo que quedó fuera

Cambiar o eliminar un proveedor, el teléfono, los productos de cada uno y los pedidos de compra. Marina pidió una lista para encontrar un correo. Díselo antes de la entrega, no después: hoy un correo equivocado solo puede corregirse con SQL, así que la primera extensión es la siguiente petición más probable.

Otro límite aceptado: un vendedor ve el correo de todos. Marina lo permitió. Si un proveedor es una persona que trabaja sola, el correo es un dato personal, y conviene volver a preguntar.

## Extensiones

1. `PATCH /suppliers/{code}` con los campos opcionales `name` y `email`, solo para gerentes. El `code` queda fuera del cuerpo, porque nunca cambia. Sobrescribir pierde quién lo cambió y cuál era la dirección, y un correo falso en un pedido de compra es un fraude conocido. Una tabla pequeña con el valor anterior, la persona y el momento cuesta poco. Como mínimo, dile a Marina que el historial no existe.
2. Una tabla `product_suppliers` con `product_id` y `supplier_id`, y la clave primaria en ambos. Una columna `supplier_id` en `products` permitiría solo uno. Pregunta si uno de ellos es el preferido antes de añadir una columna para eso: si lo es, un índice único parcial permite un proveedor preferido por producto.
3. En la práctica, sí. La parte después de la `@` nunca depende de las mayúsculas. La parte anterior podría, según el [estándar](https://www.rfc-editor.org/rfc/rfc5321#section-2.4), y casi ningún servidor lo hace. Guarda lo que la persona escribió, porque el servicio solo lo muestra. Si un día hay que comparar un correo, como en un inicio de sesión, compara en minúsculas.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)
