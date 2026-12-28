# Defect from an Issue: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

La reparación es una condición. El valor del proyecto está en el camino hasta ella, que muestra la sección siguiente. Añade también este defecto a tu `tools/defects.json`.

[`app/catalog.py`](../../../practice/m09/defect-from-an-issue/answer/app/catalog.py)

```diff
@@ -1,3 +1,2 @@
-# This project has one defect on purpose. Several files have this line, so it does not say where the defect is.
 """Products and warehouses: record them, find them and list them."""
 from sqlalchemy import Engine, func, select
@@ -65,5 +64,6 @@
         product = product_id(session, sku)
         reserved = select(func.sum(Reservation.quantity)).where(
-            Reservation.product_id == product, Reservation.state == OPEN).scalar_subquery()
+            Reservation.product_id == product, Reservation.warehouse_id == Warehouse.id,
+            Reservation.state == OPEN).scalar_subquery()
         quantity = func.coalesce(Balance.quantity, 0)
         rows = session.execute(
```

[`tests/test_catalog.py`](../../../practice/m09/defect-from-an-issue/answer/tests/test_catalog.py)

```diff
@@ -27,4 +27,14 @@
     assert [(one["sku"], one["quantity"], one["available"]) for one in items] == [
         ("CABLE-10", 65, 5), ("LAMP-E27", 25, 25), ("SWITCH-1", 0, 0)]
+
+
+def test_units_set_aside_in_one_warehouse_do_not_reduce_the_other(shop):
+    """South showed 3 of its 8 switches, because 5 were set aside in North. Both warehouses need units here."""
+    for warehouse, quantity in (("NORTH", 9), ("SOUTH", 8)):
+        shop.post("/movements", json={"sku": "SWITCH-1", "warehouse": warehouse, "reason": "purchase", "quantity": quantity})
+    for warehouse, quantity in (("NORTH", 5), ("SOUTH", 1)):
+        shop.post("/reservations", json={"sku": "SWITCH-1", "warehouse": warehouse, "quantity": quantity, "reference": "ORDER-7"})
+    assert shop.get("/products/SWITCH-1/balances").json()["balances"] == [
+        {"warehouse": "NORTH", "quantity": 9, "available": 4}, {"warehouse": "SOUTH", "quantity": 8, "available": 7}]
 
 
```

## Verificación

Ejecutado en Linux con PostgreSQL 17 en Docker. El hecho que falta está en "Nadie en Sur apartó nada": no dice que alguien en **Norte** sí lo hizo. Con 9 interruptores en Norte, 8 en Sur y 5 apartados en Norte, la primera versión responde como lo vio Bruno (abreviado):

```text
python call.py ana GET /products/SWITCH-1/balances
200 ... {"warehouse":"NORTH","quantity":9,"available":4},{"warehouse":"SOUTH","quantity":8,"available":3} ...
python call.py ana POST /movements sku=SWITCH-1 warehouse=SOUTH reason=sale quantity=8
201 {"id":10,"sku":"SWITCH-1","warehouse":"SOUTH","change":-8,"reason":"sale","balance":0}
python call.py ana GET /products/SWITCH-1/balances
200 ... {"warehouse":"NORTH","quantity":9,"available":4},{"warehouse":"SOUTH","quantity":0,"available":-5} ...
```

La venta era correcta: había 8 unidades libres en Sur. La pantalla estaba mal. La prueba de regresión falla antes de la reparación, mientras las otras 204 pasan:

```text
FAILED tests/test_catalog.py::test_units_set_aside_in_one_warehouse_do_not_reduce_the_other
1 failed, 19 passed in 1.93s
```

Después de ella, el verificador dice `m09/defect-from-an-issue: 0 problem(s).` y la suite termina con `205 passed`.

## Decisiones

- **La suposición se comprobó y se descartó, no se ignoró.** Si la venta de verdad olvidara las reservas, vender 5 cuando solo 4 están libres en Norte funcionaría. Responde 409, así que la venta sí las mira. Una petición evitó un cambio en la función más delicada del servicio.
- **El número negativo fue la mejor pista.** Ninguna regla de las existencias puede producir -5, así que el número viene de una consulta que solo lee. Eso apunta a `list_balances`, donde las reservas se sumaban para todo el producto y se restaban de cada almacén.
- **`greatest(..., 0)` se descartó.** Elimina el "menos cinco" del que se quejó Bruno y deja el 3 que le hizo perder un cliente.
- **No hay filas que reparar.** El defecto estaba en una lectura. `python tools/sql.py queries/disagreements.sql` devuelve 0 filas, porque cada saldo sigue de acuerdo con su historial.

Un buen par de respuestas. A Bruno: "Tenías razón con los 8 interruptores. La pantalla restaba los 5 que Norte había apartado, y ahora solo cuenta los de Sur. La venta era correcta, y nadie puede vender unidades prometidas. Gracias por escribir el menos cinco: nos mostró dónde buscar." A Marina: "Las ventas pueden continuar, y nunca dejaron de ser correctas. La pantalla mostraba menos unidades libres de las que había, en un almacén cuando el otro había apartado algunas, así que algunos clientes oyeron un no equivocado. Vale la pena llamar a quien quería los 6 interruptores."

## Lo que quedó fuera

Unir los dos cálculos en uno y mostrar en la pantalla quién apartó las unidades. Las dos ideas son buenas, y ninguna es este defecto. Una reparación mezclada con una mejora es más difícil de revisar y de deshacer. Se convierten en dos issues nuevas.

## Extensiones

1. `test_units_set_aside_stay_in_the_balance_and_are_not_available` fue la que más se acercó: aparta 20 lámparas en Norte y llama a `units`, que devuelve los dos almacenes. Después mira solo `[0]`, que es Norte. El número equivocado estaba en la respuesta, y nadie lo comparó. Compara toda la respuesta cuando es pequeña.
2. La protección más barata es una prueba que vende exactamente lo que muestra la pantalla, en cada almacén, y es rechazada con una unidad más. No le importa cómo calcula cada lado. Una expresión compartida también es buena, y tiene un precio: la venta suma un solo lugar, con un bloqueo, y la pantalla suma todos los lugares a la vez.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)
