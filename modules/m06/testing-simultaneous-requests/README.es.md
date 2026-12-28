# Probar peticiones simultáneas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escribir una prueba repetible que falle sin el bloqueo y pase con él

## Prerrequisitos

[Probar el contrato](../testing-the-contract/README.es.md), con tus cambios deshechos. Ahora copia las pruebas completas del contrato, que también prueban la propia herramienta, y haz un commit:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_contract.py tests/
```

## Conceptos

La prueba de M04 envía 20 ventas juntas y espera exactamente 5 aceptadas. Parece sólida, pero nada en ella hace que dos peticiones se encuentren. Los hilos empiezan, y el sistema operativo decide quién se ejecuta cuándo. Si ningún vendedor lee entre la lectura y la escritura de otro, un servicio sin el bloqueo pasa. El defecto está ahí, y la prueba está en verde.

Una prueba repetible decide el orden. La propia prueba hace el papel del primer vendedor, con una conexión propia:

1. Bloquea el saldo de 25 lámparas y no termina.
2. Envía la segunda venta por la API, en otro hilo.
3. Espera hasta que PostgreSQL diga que alguien está bloqueado por esta conexión.
4. Escribe 5 y hace el commit. La segunda venta continúa ahora y debe ver 5.

El paso 3 es el corazón. Un `sleep` en su lugar es una suposición sobre la velocidad de la máquina.

## Ejemplos

Crea `tests/test_simultaneous.py`:

```python
"""Requests that meet. The first tests decide the order themselves, so they do not depend on luck."""
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import text

LAMP = {"sku": "LAMP-E27", "warehouse": "NORTH"}
BALANCE = "FROM balances WHERE product_id = (SELECT id FROM products WHERE sku = 'LAMP-E27') AND quantity = 25 FOR UPDATE"


def wait_for_someone_blocked(connection, seconds=5):
    """Ask PostgreSQL whether a request waits for this connection, in place of guessing a time to sleep."""
    waiting = text("SELECT count(*) FROM pg_locks WHERE NOT granted AND pg_backend_pid() = ANY(pg_blocking_pids(pid))")
    limit = time.monotonic() + seconds
    while time.monotonic() < limit:
        if connection.scalar(waiting):
            return
        time.sleep(0.01)
    raise AssertionError("nobody waited for the lock")


@pytest.mark.parametrize(("path", "body"), [
    ("/movements", LAMP | {"reason": "sale", "quantity": 10}),
    ("/transfers", {"sku": "LAMP-E27", "origin": "NORTH", "destination": "SOUTH", "quantity": 10}),
    ("/reservations", LAMP | {"quantity": 10, "reference": "ORDER-7"})])
def test_a_request_waits_and_then_sees_the_new_balance(shop, engine, path, body):
    """The first seller took 20 of the 25 lamps and did not finish. The second one must not decide with the old 25."""
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        assert first.scalar(text("SELECT quantity " + BALANCE)) == 25
        second = pool.submit(shop.post, path, json=body)
        try:
            wait_for_someone_blocked(first)
            first.execute(text("UPDATE balances SET quantity = 5 WHERE quantity = 25"))
            first.execute(text("INSERT INTO movements (product_id, warehouse_id, change, reason) "
                               "SELECT product_id, warehouse_id, -20, 'sale' FROM balances WHERE quantity = 5"))
        finally:
            first.commit()
        response = second.result(timeout=10)
    assert (response.status_code, response.json().get("available")) == (409, 5)
```

`pg_locks` enumera quién espera un bloqueo, y `pg_blocking_pids` dice quién está delante. El `finally` libera la segunda petición incluso cuando la espera falla. Sin él, el pool esperaría para siempre.

Para ver qué significa la suerte, crea una prueba solo para hoy, en `tests/test_lab.py`. Queda una lámpara, y 2 o 20 vendedores la quieren, 20 veces cada uno:

```python
import pytest
from concurrent.futures import ThreadPoolExecutor

SALE = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 1}


@pytest.mark.parametrize("run", range(20))
@pytest.mark.parametrize("sellers", [2, 20])
def test_one_unit(shop, sellers, run):
    shop.post("/movements", json=SALE | {"quantity": 24})
    with ThreadPoolExecutor(sellers) as pool:
        codes = list(pool.map(lambda _: shop.post("/movements", json=SALE).status_code, range(sellers)))
    assert codes.count(201) == 1
```

Todo pasa con el bloqueo. Ahora quita `.with_for_update()` de `locked_balance`, en `app/stock.py`, y ejecuta los dos archivos, cada uno varias veces.

## Resultados esperados

Cuántas ejecuciones notaron la falta del bloqueo, en Linux con PostgreSQL 17 en Docker:

| Prueba, sin el bloqueo | Lo notó |
|---|---:|
| 2 vendedores, 1 lámpara | 1 de 60 |
| 20 vendedores, 1 lámpara | 39 de 60 |
| La prueba de M04: 20 vendedores, 5 lámparas | 10 de 10 |
| La prueba nueva, en cada una de sus tres operaciones | 10 de 10 |

La prueba de M04 funcionó bien aquí, en una máquina. Nadie promete lo mismo en otra, y las dos primeras líneas muestran cuánto depende de los números. La prueba nueva lo encuentra por construcción, y además dice qué operación olvidó el bloqueo. Conserva las dos: la antigua es Q1 como la vería Marina.

## Errores comunes

Repetir una prueba hasta que pase: una prueba que falla a veces te está diciendo algo, así que busca qué decide el orden. Una prueba de bloqueo que nunca vio la versión sin el bloqueo: tal vez no demuestra nada. Esperar sin límite: el día en que el bloqueo desaparezca, la suite se cuelga en lugar de fallar.

## Seguridad

Una conexión que bloquea una fila y nunca termina detiene a todos los que venden ese producto. En la prueba, el límite de 5 segundos y el `finally` lo evitan, y todo ocurre en el esquema de las pruebas. No intentes esto contra una base de datos en uso.

## Actividad guiada

1. Todavía sin el bloqueo, los tres casos no fallan con el mismo mensaje. ¿Cuál es diferente, y por qué? Mira qué escribe cada operación.
2. En la prueba, cambia `wait_for_someone_blocked(first)` por `pass`. Predice el resultado sin el bloqueo y después con él.
3. Deshaz los dos cambios. Alguien encuentra difícil de leer la consulta con `pg_blocking_pids` y prefiere esta. Pruébala, con el bloqueo en su lugar, y explica lo que ves:

```sql
SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = 'Lock'
```

Borra `tests/test_lab.py`, deshaz todo y haz el commit de la prueba nueva. Compara con la [respuesta](../answers/README.es.md#probar-peticiones-simultáneas).

## Resumen

No esperes a que dos peticiones se encuentren por suerte: retén la primera, espera hasta que la segunda esté realmente bloqueada y solo entonces continúa. Y mira la prueba fallar sin el bloqueo antes de confiar en ella.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Probar el contrato](../testing-the-contract/README.es.md) · [Siguiente: Probar migraciones](../testing-migrations/README.es.md)
