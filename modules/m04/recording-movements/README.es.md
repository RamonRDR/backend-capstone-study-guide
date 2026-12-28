# Registrar movimientos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Registrar entradas y salidas y rechazar las que rompen una regla

## Prerrequisitos

[Reglas de negocio en un solo lugar](../business-rules-in-one-place/README.es.md), con todas las reglas escritas y probadas y tu `docs/acceptance.md` de M01 abierto.

## Conceptos

Una venta escribe en dos lugares: el saldo baja y el historial recibe una línea. Lo decidiste en M02, y en M03 viste qué pasa cuando solo cambia uno. Ahora el servicio debe hacerlo imposible.

Todo cambio de las existencias sigue los mismos pasos, en una transacción:

1. Encontrar el producto y el almacén, o rechazar.
2. Leer el saldo.
3. Preguntar a la regla, que da el nuevo saldo o rechaza.
4. Escribir el saldo y el movimiento.

Una función, `change_balance`, hace los cuatro, y es la única puerta a la tabla `balances`. Recibe la sesión y no abre ninguna. Así, quien la llama decide qué más pertenece a la misma transacción. La próxima lección necesita exactamente eso.

Un rechazo es una excepción que atraviesa `transaction`, y la excepción lo deshace todo. Por eso una petición rechazada no deja rastro, aunque ya se haya escrito algo.

## Ejemplos

Copia tres archivos:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.3/app/catalog.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/routes.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_stock.py tests/
```

`catalog.py` ya trae las listas, que explica la última lección. En `routes.py`, borra todo desde `@router.post("/movements"` hasta el final. En `test_stock.py`, borra todo desde `def test_a_transfer_changes_both_sides` hasta el final. Las partes vuelven lección por lección. Ejecuta las pruebas, mira los 11 fallos y completa `app/stock.py` debajo de su descripción:

```python
from sqlalchemy import Engine, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app import rules
from app.catalog import product_id, warehouse_id
from app.database import transaction
from app.models import Balance, Movement


def read_balance(session: Session, product: int, warehouse: int) -> int:
    """Read the balance, and start it with 0 when the product was never here."""
    here = {"product_id": product, "warehouse_id": warehouse}
    session.execute(insert(Balance).values(**here, quantity=0).on_conflict_do_nothing())
    return session.scalars(select(Balance.quantity).filter_by(**here)).one()


def change_balance(session: Session, sku: str, code: str, change: int, reason: str) -> tuple[int, int]:
    """Change one balance and add its line to the history. Return the number of the movement and the new balance."""
    product, warehouse = product_id(session, sku), warehouse_id(session, code)
    balance = read_balance(session, product, warehouse)
    after = rules.balance_after(balance, 0, change, sku, code)
    session.execute(update(Balance).filter_by(product_id=product, warehouse_id=warehouse).values(quantity=after))
    movement = session.scalar(insert(Movement).values(
        product_id=product, warehouse_id=warehouse, change=change, reason=reason).returning(Movement.id))
    return movement, after


def record_movement(engine: Engine, sku: str, warehouse: str, reason: str, quantity: int) -> dict:
    change = rules.change_for(reason, quantity)
    with transaction(engine) as session:
        movement, balance = change_balance(session, sku, warehouse, change, reason)
    return {"id": movement, "sku": sku, "warehouse": warehouse, "change": change, "reason": reason, "balance": balance}
```

El `0` en `balance_after` es el número de unidades apartadas, algo que nadie puede hacer todavía. Añade la ruta al final de `app/routes.py`:

```python
@router.post("/movements", status_code=201, response_model=schemas.RecordedMovement, responses=refusals(404, 409, 422))
def record_movement(body: schemas.NewMovement, database: Database) -> dict:
    return stock.record_movement(database, **body.model_dump())
```

El JSON dentro de una línea de comandos se rompe en algunos shells, así que haz un cliente pequeño, `tools/call.py`, y úsalo hasta el final del módulo:

```python
"""Send one request to the local service, and print its answer.

    python tools/call.py POST /products sku=PLUG-3 "name=Plug, 3 pins"
"""
import json
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

method, path, *pairs = sys.argv[1:]
body, headers = {}, {"Content-Type": "application/json"}
for pair in pairs:
    name, _, value = pair.partition("=")
    if name == "Idempotency-Key":
        headers[name] = value
    else:
        body[name] = int(value) if value.lstrip("-").isdigit() else value
data = json.dumps(body).encode() if method == "POST" else None
try:
    answer = urlopen(Request("http://127.0.0.1:8000" + path, data, headers, method=method), timeout=10)
except HTTPError as refusal:
    answer = refusal
except TimeoutError:
    raise SystemExit("no answer: did it work or not?")
print(answer.status, answer.read().decode())
```

Crea también `tools/start-again.sql`, para que cada lección empiece con los números conocidos:

```sql
-- Empty every table of the practice database. Then run: python -m app.seed
TRUNCATE products, warehouses, balances, movements, reservations, request_keys RESTART IDENTITY;
```

Ejecuta las pruebas, reinicia el servicio y vende. Los comandos son los mismos en PowerShell:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=16
python tools/sql.py queries/what-happened.sql
```

## Resultados esperados

Las 78 pruebas pasan. Las dos respuestas y el historial, ejecutados en Linux con PostgreSQL 17 en Docker:

```text
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"15 units of LAMP-E27 are available in NORTH.","available":15}
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
2026-12-28  sale        -10     15
(4 rows)
```

La venta rechazada no aparece en ningún lugar. Después de cada prueba de `test_stock.py`, una fixture también ejecuta `disagreements.sql`, tu consulta de M03, así que ninguna prueba puede dejar un saldo sin explicación.

## Errores comunes

Llamar a `commit` dentro de `change_balance`: la segunda escritura queda fuera de la transacción. Cambiar `balances` desde otra función "solo esta vez": el historial pierde una línea. "No module named 'app.stock'" o una respuesta antigua: no se reinició el servicio. Números distintos de los de la lección: ejecuta `start-again.sql` y el seed.

## Seguridad

`start-again.sql` borra todas las filas de las seis tablas, en la base de datos de `STOCKHOUSE_DATABASE_URL`. Es solo para la base de datos de práctica. Nunca guardes un archivo así en la carpeta de un servicio cuya dirección pueda apuntar a datos reales.

## Actividad guiada

1. Para cada ejemplo del retiro en tu `docs/acceptance.md`, escribe el nombre de la prueba que lo demuestra. ¿Cuáles no tienen prueba todavía, y qué falta en el servicio?
2. Predice el estado de cada petición y los saldos al final. El interruptor nunca estuvo en ningún almacén:

```bash
python tools/call.py POST /movements sku=SWITCH-1 warehouse=SOUTH reason=purchase quantity=8
python tools/call.py POST /movements sku=SWITCH-1 warehouse=SOUTH reason=correction quantity=-1
python tools/call.py POST /movements sku=SWITCH-1 warehouse=SOUTH reason=sale quantity=-1
python tools/call.py POST /movements sku=SWITCH-1 warehouse=EAST reason=purchase quantity=8
python tools/call.py POST /movements sku=SWITCH-1 warehouse=NORTH reason=sale quantity=1
python tools/sql.py "SELECT * FROM balances ORDER BY product_id, warehouse_id"
```

3. Pon `raise RuntimeError("the power went out")` entre las dos escrituras de `change_balance`, reinicia y vende 5 lámparas. ¿Qué recibe el cliente, y qué dicen las dos tablas? Deshazlo.
4. Borra la línea que actualiza el saldo y ejecuta `tests/test_stock.py`. La prueba de la última unidad pasa y aun así termina con un error. ¿Por qué? Deshazlo.

Compara con la [respuesta](../answers/README.es.md#registrar-movimientos).

## Resumen

Encontrar, leer, preguntar a la regla, escribir los dos. Una función lo hace, una transacción lo contiene, y un rechazo lo deshace todo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Reglas de negocio en un solo lugar](../business-rules-in-one-place/README.es.md) · [Siguiente: Transferencias y transacciones](../transfers-and-transactions/README.es.md)
