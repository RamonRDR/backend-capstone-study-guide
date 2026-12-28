# Transferencias y transacciones

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Mover existencias entre almacenes de modo que cambien los dos lados o ninguno

## Prerrequisitos

[Registrar movimientos](../recording-movements/README.es.md), con tus cambios deshechos y todas las pruebas pasando.

## Conceptos

`docs/api.md` todavía tiene una pregunta abierta de M02: ¿qué motivo tienen los dos movimientos de una transferencia? Una opción no necesita nada nuevo: una venta en el Norte y una compra en el Sur. Entonces pregunta qué diría el informe de noviembre. Diez lámparas que solo cambiaron de estante contarían como vendidas, y Marina decide qué comprar con ese número.

Así que una transferencia tiene su propio motivo, `transfer`. La migración 0003 ya hace que la tabla lo acepte. El cliente no puede enviarlo a `POST /movements`, porque un movimiento solo sería media transferencia. Solo `POST /transfers` lo escribe, siempre en pares.

R4 dice que cambian los dos lados o ninguno. Cada lado ya tiene una función segura, `change_balance`. Pero dos pasos seguros no hacen una operación segura. Lo que los convierte en uno es la transacción alrededor de ambos.

## Ejemplos

Copia `tests/test_stock.py` del hito otra vez, y ahora borra desde `def test_units_set_aside_stay_in_the_balance` hasta el final. Añade la ruta:

```python
@router.post("/transfers", status_code=201, response_model=schemas.RecordedTransfer, responses=refusals(404, 409, 422))
def transfer(body: schemas.NewTransfer, database: Database) -> dict:
    return stock.transfer(database, **body.model_dump())
```

Ahora una versión mal hecha a propósito, al final de `app/stock.py`. Abre una transacción para cada lado:

```python
def transfer(engine: Engine, sku: str, origin: str, destination: str, quantity: int) -> dict:
    rules.check_transfer(origin, destination, quantity)
    changes = {origin: -quantity, destination: quantity}
    balances = {}
    for code in changes:
        with transaction(engine) as session:
            balances[code] = change_balance(session, sku, code, changes[code], rules.TRANSFER)[1]
    return {"sku": sku, "quantity": quantity, "origin": origin, "destination": destination,
            "origin_balance": balances[origin], "destination_balance": balances[destination]}
```

Ejecuta las pruebas. Después reinicia el servicio, empieza los datos otra vez y mueve 10 lámparas a un almacén que no existe:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/call.py POST /transfers sku=LAMP-E27 origin=NORTH destination=EAST quantity=10
python tools/call.py GET /products/LAMP-E27/balances
python tools/sql.py queries/disagreements.sql
```

Repáralo: una transacción, y el bucle adentro. Estas líneas reemplazan las que van de `balances = {}` hasta el final del bucle:

```python
    with transaction(engine) as session:
        balances = {code: change_balance(session, sku, code, changes[code], rules.TRANSFER)[1] for code in changes}
```

## Resultados esperados

Con la versión equivocada, ejecutada en Linux con PostgreSQL 17 en Docker:

```text
FAILED tests/test_stock.py::test_a_refused_transfer_changes_neither_side[10-NORTH-EAST-expected2]
1 failed, 16 passed in 3.40s

404 {"type":"/problems/not-found","title":"Not found","status":404,"detail":"There is no warehouse EAST."}
200 {"sku":"LAMP-E27","balances":[{"warehouse":"NORTH","quantity":15,"available":15},{"warehouse":"SOUTH","quantity":0,"available":0}]}
product_id  warehouse_id  balance  history
(0 rows)
```

El cliente lee "rechazado", y diez lámparas desaparecieron. Ni `disagreements.sql` encuentra algo: el Norte tiene 15, y su historial explica 15. Cada lado está bien solo, y el par está mal. Solo una de las cinco transferencias rechazadas en las pruebas lo muestra, la que falla en el segundo lado. Una prueba con 26 unidades falla en el primer lado y no cambia nada en las dos versiones.

Después de la reparación, las 84 pruebas pasan, y la misma petición deja el Norte con 25.

## Errores comunes

Probar solo el rechazo que llega primero: elige uno que falle después de haber escrito algo. "Deshacer" con código, con un tercer movimiento que devuelve las lámparas: ese código también puede fallar, y la base de datos ya sabe deshacer. Llamar a `record_movement` dos veces: abre su propia transacción, así que es otra vez la versión equivocada.

## Seguridad

Después de la primera transferencia, `alembic downgrade 0002` se detiene con un error, porque la tabla antigua no tiene el motivo `transfer`. Es a propósito: la alternativa sería borrar historial. Lee qué hace una migración al volver antes de contar con ella.

## Actividad guiada

1. Vuelve a la versión equivocada y pierde 10 lámparas otra vez. Escribe una consulta que encuentre medias transferencias, ya que `disagreements.sql` no puede. Después repara el código, empieza los datos otra vez, haz una transferencia correcta al Sur y comprueba que la consulta no devuelve nada.
2. Envía un movimiento con `reason=transfer`. ¿Qué capa lo rechaza, y por qué no solo la tabla?
3. Cierra la pregunta abierta en `docs/api.md` y en `docs/domain.md`. Registra la opción que rechazaste como una elección pequeña.

Compara con la [respuesta](../answers/README.es.md#transferencias-y-transacciones). Para practicar más solo la idea, mira [transacciones](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m07/transactions/README.es.md).

## Resumen

Lo que debe ocurrir junto va dentro de una transacción, y quien llama decide su tamaño. Demuéstralo con un fallo en el segundo paso, y mira los dos lados después.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Registrar movimientos](../recording-movements/README.es.md) · [Siguiente: Reservas](../reservations/README.es.md)
