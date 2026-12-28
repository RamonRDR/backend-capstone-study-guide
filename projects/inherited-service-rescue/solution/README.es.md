# Inherited Service Rescue: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

Lee primero `RESCUE.md`: el código es la mitad menor. `contract.json` se genera y no aparece aquí: ejecuta `python tools/contract.py save`. Entre las diferencias, fíjate en lo pequeñas que son las de `app/settings.py` y la de la migración, y en cuánto daño detuvo cada una.

[`RESCUE.md`](../../../practice/m09/inherited-service-rescue/answer/RESCUE.md)

```diff
@@ -1,9 +1,13 @@
 # Rescue plan
 
-Write this before you change any code, and update it when you learn something.
+Written before the first correction, and updated once, when the review of the settings found line 3.
 
 ## What I ran and what I saw
 
-TODO
+- The suite: everything passes, with four tests for the new part. They check only that an answer arrives. In `app/settings.py`, `compare=False` hides `debug` from the tests of the settings.
+- `git log`: no history of the previous team. Nobody can be asked.
+- Each new operation by hand, once right and once wrong. A return of a sale that does not exist answers 201.
+- The migrations on an empty database, and then with one return in the table. The second time, 0006 stops.
+- `queries/disagreements.sql` on a copy of the data of the shop.
 
 ## What I found, in order of risk
@@ -11,15 +15,33 @@
 | Order | What is wrong | Who loses, and what | Can it be undone? | Evidence |
 |---:|---|---|---|---|
-| 1 | TODO | | | |
+| 1 | `GET /people` gives the hash of every password to any seller | Everyone, their password | No: what was read stays read | One request as ana |
+| 2 | A return may bring back more than was sold, in parts or at the same time, and also from a purchase | Marina, the stock and the money | With corrections, one by one | Two returns of the same sale |
+| 3 | Without `STOCKHOUSE_DEBUG`, an error tells the client what happened inside | Everyone, details of the service | No | An error in a copy with the settings of the shop |
+| 4 | The search writes the text of the client inside the SQL | Everyone: today an error, and it opens the database to who knows how | No | The name of a product with an apostrophe |
+| 5 | The return and the balance are two transactions, and every error answers 201 | Marina: units that never entered, and a seller who believes they did | Yes, comparing two tables | A return whose second part fails |
+| 6 | The note of the customer goes to the log | The customer, personal data | By deleting old logs | One line of the log |
+| 7 | Migration 0006 stops when there are returns | The delivery of everything above | Yes: nothing was changed | An upgrade with one row |
+| 8 | The list of returns makes two queries for each line, without a limit | Whoever opens it, time | Yes | The queries counted with 1 and with 6 returns |
+
+The migration is seventh by the damage and first in the work: without it, no correction reaches the shop.
 
 ## What happens today, before any correction
 
-TODO
+1. Close `/people` and `/returns` at the proxy, or stop the version with them. The shop writes returns on paper, as it did before.
+2. Copy the database.
+3. Ask everyone for a new password, and end the open tokens. Do it after `/people` is closed, not before.
+4. Tell Marina what was visible, since when, and what we do not know: the log has no body, but it says which users called `/people`.
 
 ## What I leave as it is, and why
 
-TODO
+- `recorded` is now always `true`. Removing it would break whoever reads it, and it costs nothing.
+- The search reads the whole table. With a few thousand products nobody feels it. Measure first.
+- `app/people.py` and `app/users.py` could be one file. It would be a nicer name and no less risk.
+- The limit of wrong logins and HTTPS were already open in `docs/security.md`. They stay first for the next week.
+- I did not write the module again. It has two operations that people already use, and each correction has a test.
 
 ## Data that is already wrong
 
-TODO
+- Returns without units: `SELECT r.id FROM returns AS r LEFT JOIN movements AS m ON m.reason = 'return' AND m.change = r.quantity AND m.created_at BETWEEN r.created_at AND r.created_at + interval '1 minute' WHERE m.id IS NULL`. It finds candidates, not proofs. A person compares them with the shelf, and a manager corrects.
+- Sales with too much returned: `SELECT movement_id, sum(quantity) FROM returns GROUP BY movement_id`, compared with the sale. The same.
+- Logs with notes: delete the files from before the correction, after the date is written down.
```

[`app/catalog.py`](../../../practice/m09/inherited-service-rescue/answer/app/catalog.py)

```diff
@@ -1,5 +1,4 @@
-# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
 """Products and warehouses: record them, find them and list them."""
-from sqlalchemy import Engine, func, select, text
+from sqlalchemy import Engine, func, select
 from sqlalchemy.dialects.postgresql import insert
 from sqlalchemy.orm import Session
@@ -63,5 +62,6 @@
     """The products with this text in the name."""
     with transaction(engine) as session:
-        rows = session.execute(text(f"SELECT sku, name FROM products WHERE name ILIKE '%{name}%' ORDER BY sku LIMIT 50")).all()
+        rows = session.execute(select(Product.sku, Product.name).where(Product.name.icontains(name, autoescape=True))
+                               .order_by(Product.sku).limit(50)).all()
     return {"items": [dict(row._mapping) for row in rows]}
 
```

[`app/people.py`](../../../practice/m09/inherited-service-rescue/answer/app/people.py)

```diff
@@ -1,3 +1,2 @@
-# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
 """The people of the service, for the page of the manager."""
 from sqlalchemy import Engine, select
@@ -9,4 +8,5 @@
 def list_people(engine: Engine) -> dict:
     with transaction(engine) as session:
-        rows = session.execute(select(User.__table__).order_by(User.username)).all()
+        # Column by column: a new column of the table must never reach the network by itself.
+        rows = session.execute(select(User.username, User.role, User.active).order_by(User.username)).all()
     return {"items": [dict(row._mapping) for row in rows]}
```

[`app/returns.py`](../../../practice/m09/inherited-service-rescue/answer/app/returns.py)

```diff
@@ -1,10 +1,8 @@
-# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
 """Returns: a customer brings back units of a sale."""
-import logging
+from sqlalchemy import Engine, func, insert, select
 
-from sqlalchemy import Engine, insert, select
-
-from app import logs
+from app import rules
 from app.access import Person
+from app.catalog import page
 from app.database import transaction
 from app.models import Movement, Product, Return, Warehouse
@@ -15,28 +13,27 @@
 
 def record_return(engine: Engine, person: Person, sale: int, quantity: int, reason: str, note: str | None) -> dict:
-    try:
-        with transaction(engine) as session:
-            movement = session.get(Movement, sale)
-            product = session.get(Product, movement.product_id)
-            warehouse = session.get(Warehouse, movement.warehouse_id)
-            sku, code = product.sku, warehouse.code
-            number = session.scalar(insert(Return).values(
-                movement_id=sale, quantity=quantity, reason=reason, note=note, user_id=person.id).returning(Return.id))
-        with transaction(engine) as session:
-            balance = change_balance(session, person, sku, code, quantity, BACK)[1]
-        logs.record(logging.INFO, "return", sale=sale, quantity=quantity, note=note)
-        return {"recorded": True, "id": number, "sale": sale, "quantity": quantity, "balance": balance}
-    except Exception:
-        # never show an error to the customer
-        return {"recorded": False}
+    """The return, the balance and the history change together, or nothing does. A refusal goes to the client."""
+    with transaction(engine) as session:
+        # The row of the sale is the queue: two returns of the same sale pass here one at a time.
+        found = session.execute(
+            select(Movement.change, Movement.reason, Product.sku, Warehouse.code)
+            .join(Product, Product.id == Movement.product_id).join(Warehouse, Warehouse.id == Movement.warehouse_id)
+            .where(Movement.id == sale).with_for_update(of=Movement)).one_or_none()
+        if found is None:
+            raise rules.NotFound(f"There is no sale {sale}.")
+        returned = session.scalar(select(func.coalesce(func.sum(Return.quantity), 0)).where(Return.movement_id == sale))
+        rules.check_return(found.reason, -found.change, returned, quantity)
+        number = session.scalar(insert(Return).values(
+            movement_id=sale, quantity=quantity, reason=reason, note=note, user_id=person.id).returning(Return.id))
+        balance = change_balance(session, person, found.sku, found.code, quantity, BACK)[1]
+    return {"recorded": True, "id": number, "sale": sale, "quantity": quantity, "balance": balance}
 
 
-def list_returns(engine: Engine) -> dict:
-    items = []
+def list_returns(engine: Engine, after: int | None, limit: int) -> dict:
+    """The newest first, with one query for the whole page."""
+    query = (select(Return.id, Return.movement_id.label("sale"), Product.sku, Return.quantity, Return.reason, Return.note)
+             .join(Movement, Movement.id == Return.movement_id).join(Product, Product.id == Movement.product_id))
+    if after is not None:
+        query = query.where(Return.id < after)
     with transaction(engine) as session:
-        for one in session.scalars(select(Return).order_by(Return.id.desc())).all():
-            movement = session.scalars(select(Movement).where(Movement.id == one.movement_id)).one()
-            sku = session.scalar(select(Product.sku).where(Product.id == movement.product_id))
-            items.append({"id": one.id, "sale": one.movement_id, "sku": sku, "quantity": one.quantity,
-                          "reason": one.reason, "note": one.note})
-    return {"items": items}
+        return page(session.execute(query.order_by(Return.id.desc()).limit(limit + 1)).all(), limit, "id")
```

[`app/routes.py`](../../../practice/m09/inherited-service-rescue/answer/app/routes.py)

```diff
@@ -1,3 +1,2 @@
-# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
 """The operations of docs/api.md. A route reads the request, calls one function and gives its answer."""
 from typing import Annotated, Any
@@ -116,15 +115,16 @@
 
 
-@private.post("/returns", status_code=201, response_model=schemas.RecordedReturn, responses=refusals(422))
+@private.post("/returns", status_code=201, response_model=schemas.RecordedReturn, responses=refusals(404, 409, 422))
 def record_return(body: schemas.NewReturn, database: Database, person: Someone) -> dict:
     return returns.record_return(database, person, **body.model_dump())
 
 
-@private.get("/returns", response_model=schemas.ReturnList)
-def list_returns(database: Database) -> dict:
-    return returns.list_returns(database)
+@private.get("/returns", response_model=schemas.ReturnPage, responses=refusals(422))
+def list_returns(database: Database, after: After = None, limit: Limit = 50) -> dict:
+    """The newest first. Send the value of "next" as "after" to receive the next page."""
+    return returns.list_returns(database, after, limit)
 
 
-@private.get("/people")
+@private.get("/people", response_model=schemas.People, responses=refusals(403), dependencies=MANAGERS)
 def list_people(database: Database) -> dict:
     return people.list_people(database)
```

[`app/rules.py`](../../../practice/m09/inherited-service-rescue/answer/app/rules.py)

```diff
@@ -88,4 +88,13 @@
 
 
+def check_return(reason: str, sold: int, returned: int, quantity: int) -> None:
+    """Only a sale comes back, and never more of it than what left, adding up all its returns."""
+    check_units(quantity)
+    if reason != SALE:
+        raise InvalidRequest("sale", "Only a sale can be returned.")
+    if quantity > sold - returned:
+        raise NotEnoughUnits(f"{sold - returned} units of this sale can still be returned.", available=sold - returned)
+
+
 def check_open(state: str) -> None:
     """A reservation leaves the state "open" once, and never comes back."""
```

[`app/schemas.py`](../../../practice/m09/inherited-service-rescue/answer/app/schemas.py)

```diff
@@ -1,3 +1,2 @@
-# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
 """What enters and leaves the API. The rules of the stock are in rules.py; here is only the shape."""
 from datetime import datetime
@@ -111,6 +110,17 @@
 
 
-class ReturnList(BaseModel):
+class ReturnPage(BaseModel):
     items: list[ReturnLine]
+    next: int | None
+
+
+class PersonLine(BaseModel):
+    username: str
+    role: str
+    active: bool
+
+
+class People(BaseModel):
+    items: list[PersonLine]
 
 
```

[`app/settings.py`](../../../practice/m09/inherited-service-rescue/answer/app/settings.py)

```diff
@@ -1,3 +1,2 @@
-# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
 """Everything that changes from one machine to another comes from the environment."""
 import os
@@ -19,5 +18,5 @@
     database_url: str = field(repr=False)  # it carries a password, so it never reaches a log by accident
     practice: bool = False
-    debug: bool = field(default=False, compare=False)  # tell the client what went wrong inside
+    debug: bool = False  # tell the client what went wrong inside
 
 
@@ -49,3 +48,3 @@
         raise RuntimeError(f"The password in {DATABASE_URL} is public. Choose another one, "
                            f"or set {ENVIRONMENT}={PRACTICE} on your own machine")
-    return Settings(database_url=url, practice=kind == PRACTICE, debug=environment.get(DEBUG, "1") == "1")
+    return Settings(database_url=url, practice=kind == PRACTICE, debug=kind == PRACTICE and environment.get(DEBUG) == "1")
```

[`migrations/versions/0006_reason_of_a_return.py`](../../../practice/m09/inherited-service-rescue/answer/migrations/versions/0006_reason_of_a_return.py)

```diff
@@ -1,3 +1,2 @@
-# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
 """why something came back"""
 import sqlalchemy as sa
@@ -11,5 +10,7 @@
 
 def upgrade() -> None:
-    op.add_column("returns", sa.Column("reason", sa.String(20), nullable=False))
+    # Nobody asked the customers of the first returns, so the database says exactly that, and does not invent a reason.
+    op.add_column("returns", sa.Column("reason", sa.String(20), server_default="not-recorded", nullable=False))
+    op.alter_column("returns", "reason", server_default=None)
 
 
```

[`tests/test_people.py`](../../../practice/m09/inherited-service-rescue/answer/tests/test_people.py)

```python
"""The list of people is for a manager, and has nothing that a person must not see."""


def test_only_a_manager_sees_the_people_and_nobody_sees_a_hash(shop, as_seller):
    assert shop.get("/people", headers=as_seller).status_code == 403
    assert shop.get("/people").json() == {"items": [
        {"username": "ana", "role": "seller", "active": True}, {"username": "marina", "role": "manager", "active": True}]}
```

[`tests/test_returns.py`](../../../practice/m09/inherited-service-rescue/answer/tests/test_returns.py)

```diff
@@ -1,24 +1,86 @@
-# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
-"""Returns, search and people. All of it passes."""
+"""Returns and search: what must never happen again, one test for each defect that was found."""
+import io
+import logging
+from concurrent.futures import ThreadPoolExecutor
+
+import pytest
+from sqlalchemy import event, text
+
+from app import logs
+from tests.test_simultaneous import wait_for_someone_blocked
+from tests.test_stock import history, refusal, units
 
 
-def sell(shop, quantity):
-    return shop.post("/movements", json={"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": quantity}).json()["id"]
+@pytest.fixture
+def sale(shop):
+    """10 of the 25 lamps were sold."""
+    return shop.post("/movements", json={"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 10}).json()["id"]
 
 
-def test_a_return(shop):
-    response = shop.post("/returns", json={"sale": sell(shop, 10), "quantity": 2, "reason": "unwanted"})
-    assert response.status_code == 201 and response.json()["recorded"]
+def give_back(shop, sale, quantity, **more):
+    return shop.post("/returns", json={"sale": sale, "quantity": quantity, "reason": "unwanted"} | more)
 
 
-def test_the_list_of_returns(shop):
-    shop.post("/returns", json={"sale": sell(shop, 10), "quantity": 2, "reason": "unwanted"})
-    assert len(shop.get("/returns").json()["items"]) == 1
+def test_a_return_brings_the_units_back_with_a_line_in_the_history(shop, sale):
+    response = give_back(shop, sale, 2)
+    assert (response.status_code, response.json()["balance"]) == (201, 17)
+    assert units(shop)[0] == (17, 17) and history(shop)[0] == ("NORTH", 2, "return")
 
 
-def test_search(shop):
-    assert shop.get("/products/search", params={"name": "lamp"}).json()["items"][0]["sku"] == "LAMP-E27"
+def test_the_returns_of_a_sale_never_add_up_to_more_than_it(shop, sale):
+    assert give_back(shop, sale, 6).status_code == 201
+    response = give_back(shop, sale, 5)
+    assert refusal(response) == (409, "not-enough-units") and response.json()["available"] == 4
+    assert units(shop)[0] == (21, 21)
 
 
-def test_people(shop):
-    assert len(shop.get("/people").json()["items"]) == 2
+@pytest.mark.parametrize(("movement", "quantity", "expected"), [
+    (999, 1, (404, "not-found")), (1, 1, (422, "invalid-request")), (2, 0, (422, "invalid-request")), (2, -1, (422, "invalid-request"))])
+def test_what_cannot_be_returned_is_refused(shop, movement, quantity, expected):
+    """In the sample data, 1 is a purchase and 2 is a sale."""
+    assert refusal(give_back(shop, movement, quantity)) == expected and units(shop)[0] == (25, 25)
+
+
+def test_two_returns_of_the_same_sale_wait_for_each_other(shop, engine, sale):
+    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
+        first.execute(text("SELECT id FROM movements WHERE id = :id FOR UPDATE"), {"id": sale})
+        second = pool.submit(give_back, shop, sale, 10)
+        try:
+            wait_for_someone_blocked(first)
+            first.execute(text("INSERT INTO returns (movement_id, quantity, reason, user_id) VALUES (:id, 1, 'damaged', 1)"), {"id": sale})
+        finally:
+            first.commit()
+        assert refusal(second.result(timeout=10)) == (409, "not-enough-units")
+
+
+def test_the_number_of_queries_does_not_grow_with_the_list(shop, sale):
+    def queries():
+        seen = []
+        event.listen(shop.app.state.engine, "before_cursor_execute", lambda *arguments: seen.append(arguments[2]))
+        assert shop.get("/returns").status_code == 200
+        return len(seen)
+
+    give_back(shop, sale, 1)
+    first = queries()
+    for _ in range(5):
+        give_back(shop, sale, 1)
+    assert queries() == first
+
+
+def test_the_note_never_reaches_the_log(shop, sale):
+    output = io.StringIO()
+    handler = logging.StreamHandler(output)
+    handler.setFormatter(logs.JsonLine())
+    logs.logger.addHandler(handler)
+    try:
+        assert give_back(shop, sale, 1, note="Carla, blue door").status_code == 201
+    finally:
+        logs.logger.removeHandler(handler)
+    assert "request" in output.getvalue() and "Carla" not in output.getvalue()
+
+
+@pytest.mark.parametrize(("name", "found"), [("lamp", ["LAMP-E27"]), ("Neill's", ["LAMP-ON"]), ("50%", ["LAMP-50"]), ("%", ["LAMP-50"])])
+def test_the_search_takes_the_text_as_it_is(shop, name, found):
+    shop.post("/products", json={"sku": "LAMP-ON", "name": "O'Neill's desk light"})
+    shop.post("/products", json={"sku": "LAMP-50", "name": "Light, 50% power"})
+    assert [one["sku"] for one in shop.get("/products/search", params={"name": name}).json()["items"]] == found
```

## Verificación

Ejecutado en Linux con PostgreSQL 17 en Docker. Primero el servicio heredado. Su suite dice `210 passed`, y estas son las respuestas del mismo servicio:

```text
python call.py ana POST /returns sale=999 quantity=1 reason=unwanted
201 {"recorded":false,"id":null,"sale":null,"quantity":null,"balance":null}
python call.py ana POST /returns sale=2 quantity=12 reason=unwanted
201 {"recorded":true,"id":1,"sale":2,"quantity":12,"balance":37}
python call.py ana POST /returns sale=2 quantity=12 reason=unwanted
201 {"recorded":true,"id":2,"sale":2,"quantity":12,"balance":49}
python -m alembic upgrade head
psycopg.errors.NotNullViolation: column "reason" of relation "returns" contains null values
```

La última línea es el final de un mensaje largo, después de un `downgrade 0005` con esas dos devoluciones en la tabla. `GET /people`, como Ana, respondió 200 con un `password` para cada persona. Después del rescate, los mismos pasos:

```text
python call.py ana GET /people
403 {"type":"/problems/not-allowed","title":"Not allowed","status":403,"detail":"Only a manager may do this."}
python call.py ana POST /returns sale=999 quantity=1 reason=unwanted
404 {"type":"/problems/not-found","title":"Not found","status":404,"detail":"There is no sale 999."}
python call.py ana POST /returns sale=2 quantity=12 reason=unwanted
201 {"recorded":true,"id":1,"sale":2,"quantity":12,"balance":37}
python call.py ana POST /returns sale=2 quantity=12 reason=unwanted
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"0 units of this sale can still be returned.","available":0}
python tools/sql.py "SELECT id, movement_id, reason FROM returns"
id  movement_id  reason
1   2            not-recorded
(1 rows)
```

La tabla se leyó después de bajar a `0005` y subir otra vez. El verificador y la suite, con el contrato guardado:

```text
m09/inherited-service-rescue: 0 problem(s).
220 passed in 16.37s
```

## Decisiones

- **Primero lo que no puede deshacerse.** Unas existencias equivocadas pueden contarse de nuevo. Un hash que otra persona leyó no vuelve a ser secreto. Por eso `/people` va primero, aunque nadie se quejó.
- **Cierra antes de corregir.** Bloquear dos rutas en el proxy toma minutos y no necesita código. La tienda vuelve al papel para las devoluciones uno o dos días, y eso cuesta menos que otra semana de existencias equivocadas.
- **La fila de la venta es el bloqueo.** La regla trata de todas las devoluciones de una venta, así que dos devoluciones deben encontrarse en algún lugar. El saldo es el lugar equivocado, porque devoluciones de ventas distintas se esperarían sin que la regla lo necesite.
- **El `except` se eliminó, y no se mejoró.** El servicio ya sabe responder a un rechazo y a un defecto. El código que escondía los errores era la razón por la que nadie veía los demás.
- **La migración `0006` se editó.** Normalmente una migración entregada nunca cambia. Esta falló en la tienda, y PostgreSQL deshizo todo, así que nadie la tiene. Si una instalación la hubiera terminado, la corrección sería un archivo nuevo.
- **Los detalles de los errores necesitan dos decisiones.** Aparecen solo en práctica, y solo cuando alguien los pide. El valor heredado era "activado", y `compare=False` en la configuración lo escondía de las pruebas. Una opción peligrosa debe estar apagada cuando nadie dice nada.

## Lo que quedó fuera

El módulo no se escribió de nuevo. Esa idea es tentadora y cara: ya hay personas que usan estas rutas, y el código nuevo tendría sus propios defectos, sin nadie que los conozca. Un índice para la búsqueda, mejores nombres y un solo archivo para personas y usuarios están en `RESCUE.md`, con el motivo para esperar. Las filas equivocadas tampoco se corrigieron con un script. La consulta encuentra candidatos, y una persona frente al estante decide.

## Extensiones

1. "Durante algunas semanas, cualquier persona con acceso podía ver una forma revuelta de cada contraseña. No sabemos si alguien la copió, y no podemos demostrar que nadie lo hizo. Una contraseña revuelta es difícil de revertir, y una corta o común no lo es tanto. Hoy todos eligen una nueva, también en otros lugares donde usaban la misma. La página que la mostraba se cerró antes de pedir esto." Busca en el log las peticiones a `/people` antes de decir un número.
2. Cada operación nueva tiene una prueba de rechazo y una de quién no puede usarla. Cada migración se ejecuta contra una tabla con filas. Ningún `except` sin un error con nombre y un motivo. La última es la más barata, y habría mostrado algunos de los otros.
3. No es un defecto del código: nadie escribió la regla. Es una pregunta para Marina, con el costo de cada respuesta. La más pequeña es un almacén para unidades dañadas, y una transferencia a él después de la devolución. Pregunta antes de construirlo.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)
