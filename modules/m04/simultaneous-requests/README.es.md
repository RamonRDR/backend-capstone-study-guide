# Peticiones simultáneas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Reproducir una venta por encima de las existencias y evitarla con un bloqueo dentro de la transacción

## Prerrequisitos

[Reservas](../reservations/README.es.md), con tus cambios deshechos y todas las pruebas pasando.

## Conceptos

En M01, un [experimento mal hecho a propósito](../../../practice/m01/risks-and-unknowns/oversell.py) vendió 20 unidades cuando había 5. Tu servicio tiene el mismo hueco: `read_balance` lee, la regla decide, y solo entonces se escribe el saldo. Entre la lectura y la escritura, otra petición puede leer el mismo número. La transacción no cierra el hueco. Hace que las escrituras de una petición vayan juntas, y no impide que dos peticiones lean el mismo saldo.

`SELECT ... FOR UPDATE` lo cierra. Lee la fila y la bloquea hasta que termina la transacción. Quien pide la misma fila con `FOR UPDATE` espera, y luego recibe el número que dejó el primero. Las lecturas simples no esperan.

Las otras opciones tenían su propio precio:

- Un solo `UPDATE` con la condición adentro es corto, pero la condición también tendría que sumar las reservas, y la regla pasaría de Python al SQL.
- El nivel `SERIALIZABLE` deja que PostgreSQL encuentre el conflicto y rechace un lado, pero entonces cada operación necesita código para intentarlo otra vez.

El costo del bloqueo es la espera. Las ventas del mismo producto en el mismo almacén forman una fila, así que nada lento puede ocurrir mientras la fila de la tabla está bloqueada.

## Ejemplos

Añade la prueba de Q1 al final de `tests/test_stock.py` y ejecútala varias veces:

```python
def together(count, work):
    with ThreadPoolExecutor(count) as pool:
        return list(pool.map(work, range(count)))


def test_twenty_sellers_and_five_units(shop):
    sell(shop, 20)
    codes = together(20, lambda _: sell(shop, 1).status_code)
    assert (codes.count(201), codes.count(409)) == (5, 15)
    assert units(shop)[0] == (0, 0)
```

```bash
python -m pytest -q tests/test_stock.py -k twenty
```

El número cambia con la suerte de cada ejecución. Para ver el defecto siempre, agranda el hueco. Reemplaza la última línea de `read_balance` por estas, solo por ahora:

```python
    found = session.scalars(select(Balance.quantity).filter_by(**here)).one()
    __import__("time").sleep(0.1)  # temporary: everyone reads before anyone writes
    return found
```

Ejecuta la prueba otra vez. Después conserva la pausa y añade el bloqueo, `.with_for_update()`, justo antes de `.one()`. Ejecútala una vez más. Al final, quita la pausa y dale a la función un nombre que diga a la próxima persona lo que hace. Quienes la llaman, `change_balance` y `reserve`, también necesitan el nombre nuevo:

```python
def locked_balance(session: Session, product: int, warehouse: int) -> int:
    """Read the balance and keep its row until the end of the transaction. Whoever comes later waits."""
    here = {"product_id": product, "warehouse_id": warehouse}
    session.execute(insert(Balance).values(**here, quantity=0).on_conflict_do_nothing())
    return session.scalars(select(Balance.quantity).filter_by(**here).with_for_update()).one()
```

## Resultados esperados

Medido aquí, en Linux con PostgreSQL 17 en Docker:

| Versión | Ventas aceptadas, con 5 unidades | Tiempo de la prueba |
|---|---|---:|
| Sin bloqueo, 8 ejecuciones | De 15 a 20 | 0,6 s |
| Sin bloqueo, con la pausa, 4 ejecuciones | 20 todas las veces | 0,7 s |
| Con bloqueo y con la pausa, 3 ejecuciones | 5 todas las veces | 2,5 s |
| Con bloqueo, sin la pausa, 3 ejecuciones | 5 todas las veces | 0,6 s |

La tercera línea muestra la fila de espera: con una pausa de 0,1 s dentro del bloqueo, veinte vendedores necesitan dos segundos. Sin el bloqueo, la fixture también se quejó en cada ejecución, con líneas como `(1, 1, 3, -15)`: el saldo dice 3 y el historial dice -15. Ningún `CHECK` ayudó, porque cada vendedor escribió un número que no era negativo.

## Errores comunes

Un bloqueo en Python, como `threading.Lock`: una segunda copia del servicio no lo ve. Leer primero y bloquear después: el número viejo ya está en tu mano, así que lee con el bloqueo. Olvidarlo en una operación: el bloqueo protege solo de quienes también lo piden, y por eso `reserve` usa la misma función.

## Seguridad

Quita la pausa antes del commit: `git diff` no debe mostrar ningún `sleep`. Una pausa con una fila bloqueada detiene a todos los vendedores de ese producto. Por el mismo motivo, nunca esperes a una persona ni a otro servicio dentro de una transacción.

## Actividad guiada

1. M01 prometió un experimento reparado: [oversell_fixed.py](../../../practice/m04/simultaneous-requests/oversell_fixed.py). Esta es toda la diferencia en el vendedor:

```diff
-    seen = connection.execute("SELECT quantity FROM oversell_experiment").fetchone()[0]
-    time.sleep(pause)  # the seller talks to the customer
-    if seen < 1:
-        return False
-    connection.execute("UPDATE oversell_experiment SET quantity = %s", (seen - 1,))
-    return True
+    with connection.transaction():
+        seen = connection.execute("SELECT quantity FROM oversell_experiment FOR UPDATE").fetchone()[0]
+        time.sleep(pause)  # the seller talks to the customer
+        if seen < 1:
+            return False
+        connection.execute("UPDATE oversell_experiment SET quantity = %s", (seen - 1,))
+        return True
```

Predice sus cinco líneas, sin opciones y con `--sellers 5`. Después predice qué pasa si `FOR UPDATE` se queda y la línea `with connection.transaction():` se va. Estas conexiones usan autocommit.

```bash
python ../backend-capstone-study-guide/practice/m04/simultaneous-requests/oversell_fixed.py
python ../backend-capstone-study-guide/practice/m04/simultaneous-requests/oversell_fixed.py --sellers 5
```

2. Una transferencia bloquea dos filas. Añade esta prueba y ejecútala con `-k opposite`. Explica las respuestas 503 y la lentitud, y repara `transfer` con una palabra:

```python
def test_opposite_transfers_do_not_block_each_other(shop):
    assert move(shop, 12).status_code == 201
    codes = together(20, lambda number: move(shop, 1, *(("NORTH", "SOUTH") if number % 2 else ("SOUTH", "NORTH"))).status_code)
    assert codes == [201] * 20 and units(shop) == [(13, 13), (12, 12)]
```

3. Escribe `docs/decisions/0004-lock-the-balance-before-reading-it.md` con las opciones, el precio y lo que te haría revisarla. Añádela a la lista.

Compara con la [respuesta](../answers/README.es.md#peticiones-simultáneas). Para saber más sobre bloqueos, mira [bloqueos y concurrencia](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m07/locking-concurrency/README.es.md).

## Resumen

Bloquea la fila, léela, decide y escribe, todo en una transacción corta. Quien cambia lo disponible pide el mismo bloqueo, y dos bloqueos se toman siempre en el mismo orden.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Reservas](../reservations/README.es.md) · [Siguiente: Reintentos seguros](../safe-retries/README.es.md)
