# Desafíos: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## 1. El mismo código dos veces

[`app/catalog.py`](../../practice/m11/the-same-code-twice/answer/app/catalog.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """Products and warehouses: record them, find them and list them."""
 from sqlalchemy import Engine, func, select
@@ -35,7 +34,7 @@
 def add_warehouse(engine: Engine, code: str, name: str) -> dict:
     with transaction(engine) as session:
-        if session.scalar(select(Warehouse.id).where(Warehouse.name == name)):
+        new = insert(Warehouse).values(code=code, name=name).on_conflict_do_nothing(index_elements=["code"])
+        if session.scalar(new.returning(Warehouse.id)) is None:
             raise AlreadyExists(f"There is already a warehouse {code}.")
-        session.execute(insert(Warehouse).values(code=code, name=name))
     return {"code": code, "name": name}
 
```

La función preguntaba por el nombre, y la tabla protege el código. Por eso un código repetido pasaba la pregunta, encontraba la restricción única y se convertía en un 500, y un nombre repetido se rechazaba sin motivo. Lo notas al comparar lo que pregunta la función con lo que promete la tabla. La reparación deja decidir a la base de datos: `ON CONFLICT DO NOTHING` inserta o no devuelve ninguna fila, y ninguna fila quiere decir que el código ya estaba en uso.

Preguntar primero por el código e insertar después también pasa el verificador, porque sus pruebas envían una petición a la vez. Con dos peticiones iguales juntas, ninguna encontraría nada, y la segunda volvería a fallar con 500. El verificador no ve esa diferencia, y quien revisa debería verla. Una actualización en lugar del rechazo es peor: la segunda persona cambiaría el nombre del almacén de la primera sin saberlo.

## 2. Lo que dejó de venderse

[`queries/what-stopped-selling.sql`](../../practice/m11/what-stopped-selling/answer/queries/what-stopped-selling.sql)

```diff
@@ -1,10 +1,16 @@
--- This query has defects on purpose. It belongs to a challenge.
 -- Which products have units, and no sale since November 25, 2026? One line for each product.
-SELECT p.sku, sum(b.quantity) AS quantity, to_char(max(m.created_at) AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS last_sale
+SELECT p.sku, b.quantity, to_char(s.latest AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS last_sale
 FROM products AS p
-JOIN balances AS b ON b.product_id = p.id
-JOIN movements AS m ON m.product_id = p.id
-WHERE m.reason = 'sale' AND m.created_at < '2026-11-25T00:00:00Z'
-GROUP BY p.sku
-HAVING sum(b.quantity) > 0
-ORDER BY last_sale, p.sku;
+JOIN (
+    SELECT product_id, sum(quantity) AS quantity
+    FROM balances
+    GROUP BY product_id
+) AS b ON b.product_id = p.id
+LEFT JOIN (
+    SELECT product_id, max(created_at) AS latest
+    FROM movements
+    WHERE reason = 'sale'
+    GROUP BY product_id
+) AS s ON s.product_id = p.id
+WHERE b.quantity > 0 AND (s.latest IS NULL OR s.latest < '2026-11-25T00:00:00Z')
+ORDER BY s.latest NULLS FIRST, p.sku;
```

Había tres errores. La consulta unía directamente los saldos y las ventas de un producto, y cada saldo se contaba una vez por cada venta: 25 lámparas y dos ventas daban 50. La fecha en el `WHERE` quitaba las ventas recientes antes de la pregunta "¿cuál fue la última?", y un producto vendido ayer parecía olvidado por culpa de una venta antigua. Y un `JOIN` común perdía los productos sin ninguna venta, que son los mejores candidatos para la promoción.

La reparación suma cada lado por separado, en su propia subconsulta, y solo entonces los une, con un `LEFT JOIN` para las ventas. Notas los tres cuando cuentas a mano un producto con dos ventas, uno con una venta antigua y otra reciente, y uno que nunca se vendió. El verificador no ve que la fecha está fija dentro de la consulta. Para un informe de cada mes, debería ser un parámetro.

## 3. El estante con límite

[`app/errors.py`](../../practice/m11/the-shelf-with-a-limit/answer/app/errors.py)

```diff
@@ -1,3 +1,2 @@
-# This file has parts missing on purpose. It belongs to a challenge.
 """Every refusal has the same format, application/problem+json, also the ones that the framework creates."""
 import logging
@@ -18,4 +17,5 @@
     rules.AlreadyExists: ("already-exists", 409, "It already exists"),
     rules.NotEnoughUnits: ("not-enough-units", 409, "Not enough units"),
+    rules.TooManyUnits: ("too-many-units", 409, "Too many units"),
     rules.ReservationClosed: ("reservation-closed", 409, "The reservation is closed"),
     rules.KeyReused: ("key-reused", 422, "The key belongs to another request"),
```

[`app/rules.py`](../../practice/m11/the-shelf-with-a-limit/answer/app/rules.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """The rules of the stock, without HTTP and without a database, so that each one can be tested alone."""
 
@@ -85,5 +84,5 @@
     if change < 0 and -change > available:
         raise NotEnoughUnits(f"{available} units of {sku} are available in {warehouse}.", available=available)
-    if change > MOST_UNITS:
+    if balance + change > MOST_UNITS:
         raise TooManyUnits(f"{warehouse} may hold {MOST_UNITS} units of {sku}.", limit=MOST_UNITS)
     return balance + change
```

La regla comparaba el número equivocado. Miraba las unidades que entran, y una petición nunca trae más de un millón, así que la condición nunca era verdadera. Lo que debe caber es el saldo después del cambio. Una prueba en el borde lo muestra: 10 lugares libres, comprar 11. El segundo hueco era silencioso: el rechazo nuevo no tenía línea en la tabla de problemas, así que la primera compra rechazada sería un 500, justo lo que el trabajo quería quitar.

La regla vive en `balance_after`, y por eso compras, correcciones y transferencias la reciben juntas, y la transacción deshace el origen de una transferencia rechazada. El estado es 409 porque la petición está bien escrita y no cabe en las existencias de ahora. El verificador no ve si `docs/api.md` nombra el tipo nuevo, ni si la base de datos rechaza el número por sí misma. Un cliente necesita lo primero antes de la entrega.

## 4. Pruebas que no notan nada

[`tests/test_transfers.py`](../../practice/m11/tests-that-notice-nothing/answer/tests/test_transfers.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose: its tests pass, and notice almost nothing. It belongs to a challenge.
 """Units that go from one warehouse to another. North starts with 25 lamps, and South with none."""
 
@@ -12,24 +11,22 @@
 
 def test_both_warehouses_change(shop):
-    before = lamps(shop)
     move(shop, 10)
-    assert lamps(shop) != before
+    assert lamps(shop) == [15, 10]
 
 
 def test_the_answer_has_the_two_balances(shop):
     answer = move(shop, 10).json()
-    assert "origin_balance" in answer and "destination_balance" in answer
+    assert (answer["origin_balance"], answer["destination_balance"]) == (15, 10)
 
 
 def test_the_history_says_that_it_was_a_transfer(shop):
     move(shop, 10)
-    for line in shop.get("/products/LAMP-E27/movements").json()["items"]:
-        if line["reason"] == "transfer":
-            assert line["change"] != 0
+    newest = shop.get("/products/LAMP-E27/movements", params={"limit": 2}).json()["items"]
+    assert sorted((line["warehouse"], line["change"], line["reason"]) for line in newest) == [
+        ("NORTH", -10, "transfer"), ("SOUTH", 10, "transfer")]
 
 
 def test_the_same_warehouse_is_refused(shop):
-    try:
-        assert move(shop, 10, "NORTH", "NORTH").status_code == 422
-    except AssertionError:
-        print("the same warehouse was accepted")
+    answer = move(shop, 10, "NORTH", "NORTH")
+    assert (answer.status_code, answer.json()["type"]) == (422, "/problems/invalid-request")
+    assert lamps(shop) == [25, 0]
```

Cada prueba tenía una manera distinta de no ver nada. "Algo cambió" es verdad para el resultado correcto y también para la mayoría de los incorrectos. Preguntar si un campo existe no dice nada de su valor. Un bucle con una condición dentro pasa cuando ninguna línea cumple la condición, y un historial sin ninguna transferencia quedaba en verde. Y la última prueba capturaba su propio fallo y solo mostraba un mensaje.

La reparación compara con números contados a mano: 25 y 0 pasan a ser 15 y 10. La cantidad 10 es una buena elección, porque los dos saldos quedan distintos, y un intercambio se puede ver. Notas pruebas así rompiendo el servicio a propósito y ejecutándolas, y no leyendo que pasaron. El verificador conoce solo cuatro defectos. No dice que la suite esté completa: nada aquí intenta una transferencia rechazada que ya cambió uno de los lados.

## 5. El historial de un almacén

[`app/catalog.py`](../../practice/m11/the-history-of-one-warehouse/answer/app/catalog.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """Products and warehouses: record them, find them and list them."""
 from sqlalchemy import Engine, func, select
@@ -88,6 +87,5 @@
         if after is not None:
             query = query.where(Movement.id < after)
-        result = page(session.execute(query.order_by(Movement.id.desc()).limit(limit + 1)).all(), limit, "id")
-    if warehouse is not None:
-        result["items"] = [line for line in result["items"] if line["warehouse"] == warehouse]
-    return result
+        if warehouse is not None:
+            query = query.where(Movement.warehouse_id == warehouse_id(session, warehouse))
+        return page(session.execute(query.order_by(Movement.id.desc()).limit(limit + 1)).all(), limit, "id")
```

[`app/routes.py`](../../practice/m11/the-history-of-one-warehouse/answer/app/routes.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """The operations of docs/api.md. A route reads the request, calls one function and gives its answer."""
 from typing import Annotated, Any
@@ -96,5 +95,5 @@
              responses=refusals(404, 422))
 def list_movements(sku: SkuInPath, database: Database, person: Someone, after: After = None, limit: Limit = 50,
-                   warehouse: str | None = None) -> dict:
+                   warehouse: schemas.Code | None = None) -> dict:
     """The newest first. Send the value of "next" as "after" to receive the next page."""
     return catalog.list_movements(database, person.role, sku, after, limit, warehouse)
```

[`contract.json`](../../practice/m11/the-history-of-one-warehouse/answer/contract.json)

```diff
@@ -1693,4 +1693,25 @@
               "type": "integer"
             }
+          },
+          {
+            "in": "query",
+            "name": "warehouse",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "examples": [
+                    "NORTH"
+                  ],
+                  "maxLength": 20,
+                  "pattern": "^[A-Z0-9]+(-[A-Z0-9]+)*$",
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "title": "Warehouse"
+            }
           }
         ],
```

El filtro se ejecutaba en Python, después de que la base de datos ya había cortado la página. Los dos movimientos más nuevos de la lámpara son del Sur, así que la primera página del Norte con límite 2 no tenía nada, y `next` todavía apuntaba a más. Ninguna línea se perdía para un cliente que sigue todas las páginas, y por eso parecía correcto en una máquina con pocas filas. La condición pertenece a la consulta, antes del `LIMIT`, para que la página y la fila extra se cuenten entre las líneas correctas.

La función `warehouse_id` además da el 404 gratis, mientras que una comparación con el texto del código convertiría un error de escritura en una lista vacía. El tipo `schemas.Code` da el 422. El verificador no mide nada: en una tabla grande, un almacén con pocos movimientos hace que PostgreSQL lea muchas filas de los otros. Mide antes de crear un índice con `warehouse_id`.

## 6. La contraseña olvidada

[`app/users.py`](../../practice/m11/the-forgotten-password/answer/app/users.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """Add or disable a person, or give a new password. There is no route for this, so that nobody can do it from the network.
 
@@ -23,9 +22,13 @@
 
 
+def check_password(password: str) -> None:
+    if len(password) < SHORTEST:
+        raise SystemExit(f"The password needs at least {SHORTEST} characters.")
+
+
 def add(engine: Engine, username: str, role: str, password: str) -> None:
     if len(username) > LONGEST_NAME or not re.fullmatch(USERNAME, username):
         raise SystemExit(f"A name has small letters and numbers, with . or - between them, up to {LONGEST_NAME}.")
-    if len(password) < SHORTEST:
-        raise SystemExit(f"The password needs at least {SHORTEST} characters.")
+    check_password(password)
     with transaction(engine) as session:
         new = insert(User).values(username=username, role=role, password=hash_password(password)).on_conflict_do_nothing()
@@ -44,7 +47,12 @@
 
 def change_password(engine: Engine, username: str, password: str) -> None:
-    """Whoever forgot the password can enter again."""
+    """The old password stops, and so does whoever entered with it. A disabled person stays disabled."""
+    check_password(password)
+    hashed = hash_password(password)  # this is slow, and must not hold a connection
     with transaction(engine) as session:
-        session.execute(update(User).where(User.username == username).values(password=hash_password(password), active=True))
+        found = session.scalar(update(User).where(User.username == username).values(password=hashed).returning(User.id))
+        if found is None:
+            raise SystemExit(f"Nobody has the name {username}.")
+        session.execute(delete(Token).where(Token.user_id == found))  # every open session of this person
 
 
```

El camino feliz funcionaba, y los cuatro huecos estaban alrededor. Los tokens seguían abiertos, así que quien había entrado con la contraseña robada continuaba dentro hasta una hora, justo el caso en que el cambio más importa. `active=True` traía de vuelta a alguien que dejó la tienda. Un nombre desconocido no cambiaba ninguna fila, y el comando aun así respondía "Done.". Y el mínimo de 12 caracteres existía solo en `add`, así que una segunda puerta tenía una cerradura más débil.

Los notas al preguntar qué más es verdad sobre una persona además de la contraseña. El hash nuevo y el fin de los tokens van en una transacción, y no existe un momento con solo la mitad. El verificador no ve quién ejecuta el comando ni cómo llega la contraseña nueva a Ana: hoy una persona sabe la contraseña de otra. Tampoco queda registro del cambio, y una tienda de verdad pediría uno.

## 7. La segunda entrega

[`app/stock.py`](../../practice/m11/the-second-delivery/answer/app/stock.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
 from collections.abc import Callable
@@ -122,9 +121,10 @@
 
 def close_reservation(engine: Engine, person: Person, number: int, state: str) -> dict:
-    """Release or deliver. The same request again receives the same answer."""
+    """Release or deliver. The first request finds it open and does the work. The same one again only reads the result."""
     with transaction(engine) as session:
-        found = read_reservation(session, number)
-        if found["state"] != state:
-            rules.check_open(found["state"])
+        found = read_reservation(session, number, lock=True)
+        if found["state"] == state:
+            return found
+        rules.check_open(found["state"])
         session.execute(update(Reservation).where(Reservation.id == number).values(state=state, closed_by=person.id))
         if state == rules.DELIVERED:
```

El cambio saltaba la comprobación del estado y después hacía todo el trabajo otra vez: otra venta, y la última persona firmaba como quien cerró. También leía la reserva sin el bloqueo, y dos peticiones podían verla abierta. El estado es lo que hace repetible esta operación. Cuando ya dice lo que pidió el cliente, no queda nada que hacer salvo responder, antes de cualquier escritura. El bloqueo va primero, porque la respuesta de una petición que esperó debe usar el estado nuevo.

No hace falta una clave de idempotencia: la reserva tiene un número, y solo puede terminar una vez. Una venta es distinta, porque dos ventas iguales pueden ser reales las dos. El verificador no lee `docs/api.md`, que todavía promete un 409 la segunda vez. Tampoco decide la pregunta difícil: una segunda persona que pulsa "entregar" por error ahora ve un éxito, y solo el `state` y el historial cuentan la verdad.

## 8. Contar el estante

[`app/rules.py`](../../practice/m11/counting-the-shelf/answer/app/rules.py)

```diff
@@ -32,4 +32,8 @@
 
 class NotEnoughUnits(Refusal):
+    pass
+
+
+class BalanceChanged(Refusal):
     pass
 
@@ -82,4 +86,13 @@
 
 
+def change_of_count(balance: int, seen: int, counted: int) -> int:
+    """When the number on the screen is old, only a new count can say what is really missing."""
+    if counted < 0:
+        raise InvalidRequest("counted", "A shelf cannot have less than 0 units.")
+    if balance != seen:
+        raise BalanceChanged(f"The balance is now {balance}. Count again.", balance=balance)
+    return counted - balance
+
+
 def check_transfer(origin: str, destination: str, quantity: int) -> None:
     check_units(quantity)
```

[`app/stock.py`](../../practice/m11/counting-the-shelf/answer/app/stock.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
 from collections.abc import Callable
@@ -71,10 +70,11 @@
 def record_count(engine: Engine, person: Person, sku: str, warehouse: str, counted: int, seen: int) -> dict:
     """Someone counted the shelf. "seen" is the balance that was on the screen when the count began."""
+    rules.check_reason(person.role, rules.CORRECTION)
     with transaction(engine) as session:
-        place = {"product_id": product_id(session, sku), "warehouse_id": warehouse_id(session, warehouse)}
-        balance = session.scalar(select(Balance.quantity).filter_by(**place)) or 0
-        session.execute(update(Balance).filter_by(**place).values(quantity=counted))
-        session.execute(insert(Movement).values(**place, change=counted - balance, reason=rules.CORRECTION, user_id=person.id))
-    return {"sku": sku, "warehouse": warehouse, "change": counted - balance, "balance": counted}
+        balance = locked_balance(session, product_id(session, sku), warehouse_id(session, warehouse))
+        change = rules.change_of_count(balance, seen, counted)
+        if change:
+            change_balance(session, person, sku, warehouse, change, rules.CORRECTION)
+    return {"sku": sku, "warehouse": warehouse, "change": change, "balance": counted}
 
 
```

La función antigua escribía el número contado encima de lo que hubiera. Si se vendían 5 lámparas durante el recuento, el saldo volvía a un número de antes de la venta. El número `seen` es una comprobación optimista: nadie mantiene un bloqueo mientras Marina camina, y el servicio solo pregunta al final si el mundo sigue igual. Esa comparación necesita un bloqueo propio, corto. Sin él, la venta puede terminar entre la comparación y la escritura, y la prueba con una venta en medio encuentra exactamente esto.

Aplicar la diferencia al saldo nuevo parece más amable, y es una suposición: el servicio no puede saber si las 5 lámparas salieron del estante antes o después de ser contadas. El verificador no ve una venta y una compra que devuelven el saldo al mismo número. Un número de versión para cada saldo las notaría, al costo de una columna nueva.

## 9. Un pedido con muchas líneas

[`app/stock.py`](../../practice/m11/an-order-with-many-lines/answer/app/stock.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
 from collections.abc import Callable
@@ -85,10 +84,21 @@
 
 def sell_order(engine: Engine, person: Person, warehouse: str, lines: list[dict], key: str | None = None) -> dict:
-    """Sell every line of an order. Each line has "sku" and "quantity"."""
-    sold = []
+    """Sell every line of an order, or none. Each line has "sku" and "quantity"."""
+    if not lines:
+        raise rules.InvalidRequest("lines", "An order needs at least one line.")
+    units: dict[str, int] = {}
     for line in lines:
-        answer = record_movement(engine, person, line["sku"], warehouse, rules.SALE, line["quantity"])
-        sold.append({"sku": line["sku"], "quantity": line["quantity"], "balance": answer["balance"]})
-    return {"warehouse": warehouse, "lines": sold}
+        rules.check_units(line["quantity"])
+        units[line["sku"]] = units.get(line["sku"], 0) + line["quantity"]
+    order = sorted(units.items())
+
+    def work() -> dict:
+        # Always in the order of the codes: two orders with the same products never wait for each other.
+        return {"warehouse": warehouse, "lines": [
+            {"sku": sku, "quantity": quantity, "balance": change_balance(session, person, sku, warehouse, -quantity, rules.SALE)[1]}
+            for sku, quantity in order]}
+
+    with transaction(engine) as session:
+        return once(session, key, {"by": person.id, "order": [warehouse, *map(list, order)]}, work)
 
 
```

`record_movement` abre su propia transacción, así que un bucle sobre ella solo puede dar medios pedidos. Las piezas que hay que unir están un nivel más abajo: una `transaction`, `once` para la clave y `change_balance` para cada producto. El orden de los bloqueos es la parte que ninguna prueba simple muestra. Un pedido de lámparas y cables junto a uno de cables y lámparas tendrían, cada uno, una fila que el otro necesita, y PostgreSQL detendría a uno de ellos. Ordenar una vez resuelve los bloqueos, la respuesta y la comparación de la petición repetida.

Sumar primero las líneas de un producto da un movimiento y un rechazo sobre la cantidad entera. También esconde algo: 5 y -2 suman 3, así que cada línea se comprueba antes de la suma. El verificador no ve cuánto duran los bloqueos. Un pedido con cientos de líneas retiene muchos saldos, y todos los que venden lo esperan, así que la ruta debería tener un límite de líneas.

## 10. Productos sin nombre

[`app/schemas.py`](../../practice/m11/products-without-a-name/answer/app/schemas.py)

```diff
@@ -3,5 +3,5 @@
 from typing import Annotated, Literal
 
-from pydantic import BaseModel, ConfigDict, Field
+from pydantic import BaseModel, ConfigDict, Field, field_validator
 
 from app.rules import LONGEST_NAME, USERNAME
@@ -37,4 +37,11 @@
     sku: Sku
     name: Name
+
+    @field_validator("name")
+    @classmethod
+    def has_text(cls, name: str) -> str:
+        if not name.strip():
+            raise ValueError("The name needs more than spaces.")
+        return name
 
 
```

[`migrations/versions/0005_products_have_a_name.py`](../../practice/m11/products-without-a-name/answer/migrations/versions/0005_products_have_a_name.py)

```diff
@@ -1,3 +1,2 @@
-# This migration has defects on purpose. It belongs to a challenge.
 """every product has a name"""
 from alembic import op
@@ -12,10 +11,10 @@
 
 def upgrade() -> None:
-    op.execute("UPDATE products SET name = btrim(name)")
-    op.execute("DELETE FROM products WHERE name = '' AND id NOT IN (SELECT product_id FROM movements)")
-    op.execute("UPDATE products SET name = 'Unknown' WHERE name = ''")
-    op.create_check_constraint(op.f(NAME), "products", "name <> ''")
+    # The code is the only thing that the shop surely knows about these products.
+    op.execute("UPDATE products SET name = sku WHERE btrim(name) = ''")
+    op.create_check_constraint(op.f(NAME), "products", "btrim(name) <> ''")
 
 
 def downgrade() -> None:
-    pass
+    """The rule goes away. The names stay: a product called by its code is better than one without a name."""
+    op.drop_constraint(op.f(NAME), "products", type_="check")
```

La migración limpiaba más de lo que se pidió. Quitaba espacios de nombres que estaban bien, borraba los productos sin historial y daba "Unknown" a los otros, así que tres productos quedaban con el mismo nombre y nadie podía distinguirlos. La vuelta atrás no hacía nada. Una base de datos vacía no muestra nada de esto.

La reparación toca solo las filas que rompen la regla, y usa lo único que seguro es verdad sobre ellas, el código. La segunda mitad es fácil de olvidar. El esquema de la 1.0 acepta un nombre de un espacio, así que con la restricción nueva una petición que funcionaba sería un 500. Cuando una regla entra en la base de datos, busca la puerta que ahora debe explicarla. El verificador no ve que hubo nombres que cambiaron sin dejar rastro. Antes de la entrega, haz la lista de los productos que van a cambiar y envíasela a Marina: quizá sepa los nombres reales.

## 11. Esperar con un límite

[`app/database.py`](../../practice/m11/waiting-with-a-limit/answer/app/database.py)

```diff
@@ -1,8 +1,7 @@
-# This file has defects on purpose. It belongs to a challenge.
 """The only place that knows how to reach PostgreSQL."""
 from collections.abc import Iterator
 from contextlib import contextmanager
 
-from sqlalchemy import Engine, create_engine, event, select
+from sqlalchemy import Engine, create_engine, make_url, select
 from sqlalchemy.exc import InterfaceError, OperationalError, ProgrammingError, SQLAlchemyError
 from sqlalchemy.orm import Session
@@ -17,13 +16,14 @@
 
 
-def build_engine(url: str, lock_seconds: int | None = 5) -> Engine:
+def build_engine(url: str, lock_seconds: int | None = None) -> Engine:
+    """Without lock_seconds nothing limits a wait: a migration may need to wait for the one that came first."""
+    if lock_seconds is not None:
+        # PostgreSQL reads these options when the connection begins, so no transaction can undo them.
+        address = make_url(url)
+        options = f"{address.query.get('options', '')} -c lock_timeout={lock_seconds}s"
+        url = address.update_query_dict({"options": options.strip()})
     # pool_pre_ping replaces a connection that died while the database was away.
     # hide_parameters keeps the values of a failed statement, such as the hash of a password, out of the error.
-    engine = create_engine(url, pool_pre_ping=True, hide_parameters=True, connect_args={"connect_timeout": 3})
-    if lock_seconds is not None:
-        @event.listens_for(engine, "connect")
-        def limit(connection, record) -> None:
-            connection.execute(f"SET lock_timeout = '{lock_seconds}s'")
-    return engine
+    return create_engine(url, pool_pre_ping=True, hide_parameters=True, connect_args={"connect_timeout": 3})
 
 
```

[`app/settings.py`](../../practice/m11/waiting-with-a-limit/answer/app/settings.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """Everything that changes from one machine to another comes from the environment."""
 import os
@@ -35,4 +34,12 @@
 
 
+def read_lock_seconds(environment: Mapping[str, str]) -> int:
+    """From 1 to 60. For PostgreSQL, 0 would mean no limit, so it is refused like any other mistake."""
+    text = environment.get(LOCK_SECONDS, "5")
+    if text not in map(str, range(1, 61)):
+        raise RuntimeError(f"{LOCK_SECONDS} must be a whole number from 1 to 60")
+    return int(text)
+
+
 def load_settings(environment: Mapping[str, str] = os.environ) -> Settings:
     """Fail at startup, with the name of the variable and never its value.
@@ -49,3 +56,3 @@
         raise RuntimeError(f"The password in {DATABASE_URL} is public. Choose another one, "
                            f"or set {ENVIRONMENT}={PRACTICE} on your own machine")
-    return Settings(database_url=url, practice=kind == PRACTICE, lock_seconds=int(environment.get(LOCK_SECONDS, "5")))
+    return Settings(database_url=url, practice=kind == PRACTICE, lock_seconds=read_lock_seconds(environment))
```

Un `SET` dentro de una transacción se deshace con ella. El código lo ejecutaba cuando nacía la conexión, así que era parte de la primera transacción: si esta terminaba bien, el límite quedaba, y si una regla rechazaba la petición, el límite desaparecía en silencio. La respuesta pasa `lock_timeout` en las opciones de la conexión, que existen antes de cualquier transacción, y las une con las que ya tenía la dirección. Sin ese cuidado, las pruebas saldrían de su propio esquema.

Para PostgreSQL, el número 0 quiere decir "sin límite", lo contrario de lo que espera quien escribe 0. El valor por defecto de `build_engine` era el tercer hueco: una migración que espera a otra está haciendo lo correcto. El verificador no decide el mejor número. Cinco segundos es una suposición hasta que midas un día con mucho trabajo. El límite tampoco cura la causa: una transacción olvidada necesita que alguien la encuentre y la termine.

## 12. Causas en el log

[`tools/causes.py`](../../practice/m11/causes-in-the-log/answer/tools/causes.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """Group the failures of the log by their cause.
 
@@ -11,24 +10,41 @@
 
 
-def cause_of(entry: dict) -> str:
-    return f"{entry['error']} at {entry['where']}" if entry["event"] == "defect" else entry["reason"]
+def entries(lines: Iterable[str]) -> list[dict]:
+    """The lines of the service. The rest of the file, such as a message of the server, is not JSON or has no event."""
+    found = []
+    for line in lines:
+        try:
+            entry = json.loads(line)
+        except ValueError:
+            continue
+        if isinstance(entry, dict) and "event" in entry:
+            found.append(entry)
+    return found
+
+
+def cause_of(entry: dict) -> str | None:
+    if entry["event"] == "defect":
+        return f"{entry['error']} at {entry['where']}"
+    return entry["reason"] if entry["event"] == "database unavailable" else None
 
 
 def causes(lines: Iterable[str]) -> list[dict]:
     """One item for each cause, and the one with more requests first."""
-    groups: dict[str, dict] = {}
-    cause = "unknown"
-    for line in lines:
-        entry = json.loads(line)
-        if entry["event"] in ("defect", "database unavailable"):
-            cause = cause_of(entry)
-        elif entry["event"] == "request" and entry["status"] >= 500:
-            group = groups.setdefault(cause, {
-                "cause": cause, "requests": 0, "people": 0, "routes": [], "first": entry["time"], "last": entry["time"]})
-            group["requests"] += 1
-            group["people"] += "user" in entry
-            group["routes"] = sorted({*group["routes"], entry["route"]})
-            group["last"] = entry["time"]
-    return sorted(groups.values(), key=lambda one: (-one["requests"], one["first"]))
+    known = entries(lines)
+    # First every reason, and then the requests: with several copies, the order of the lines says nothing.
+    reasons = {entry["request"]: cause_of(entry) for entry in known if cause_of(entry)}
+    groups: dict[str, list[dict]] = {}
+    for entry in known:
+        if entry["event"] == "request" and entry["status"] >= 500:
+            groups.setdefault(reasons.get(entry["request"], f"status {entry['status']}"), []).append(entry)
+    result = [{
+        "cause": cause,
+        "requests": len(group),
+        "people": len({entry["user"] for entry in group if "user" in entry}),
+        "routes": sorted({entry["route"] for entry in group if "route" in entry}),
+        "first": min(entry["time"] for entry in group),
+        "last": max(entry["time"] for entry in group),
+    } for cause, group in groups.items()]
+    return sorted(result, key=lambda one: (-one["requests"], one["first"]))
 
 
```

La herramienta creía en el vecino: el último motivo que leía era la causa del siguiente fallo. Eso solo es verdad mientras ocurre una petición a la vez. Con dos juntas, una recibía el motivo de la otra, y un fallo sin motivo heredaba uno antiguo. El número de la petición existe exactamente para unir líneas que están lejos una de la otra. La respuesta lee primero todos los motivos y después las peticiones, así que el orden no importa, y usa la hora menor y la mayor.

Un archivo real también tiene líneas del servidor y una línea cortada a la mitad. Una de ellas no debe detener el diagnóstico, y `42` también es JSON válido. El verificador no ve la memoria: la respuesta guarda todas las líneas, lo que sirve para una mañana y no para un año. Tampoco puede contar a quien se rindió antes de enviar una petición.

---

[Guía](../../docs/localized/README.es.md) · [Volver a los enunciados](../../challenges/README.es.md)
