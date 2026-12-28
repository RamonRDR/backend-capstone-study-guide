# Reservas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Modelar una reserva por sus estados y permitir solo los cambios válidos entre ellos

## Prerrequisitos

[Transferencias y transacciones](../transfers-and-transactions/README.es.md), con la transferencia reparada y todas las pruebas pasando.

## Conceptos

Un cliente vendrá el viernes por 20 lámparas. Siguen en el estante, y nadie puede venderlas. Una reserva es esa promesa. Lo difícil es que cambia con el tiempo, y que algunos cambios no tienen sentido, como entregar dos veces.

Así que dale estados y escribe cada cambio que es válido. Todo lo que está fuera de la tabla se rechaza:

| De | A | Qué pasa con las existencias |
|---|---|---|
| Nada | `open` | El saldo queda igual, y las unidades dejan de estar disponibles |
| `open` | `released` | Las unidades vuelven a estar disponibles |
| `open` | `delivered` | Las unidades salen, y el historial recibe una venta |

Disponible es el saldo menos las reservas abiertas. Se calcula en cada petición y nunca se guarda, así que no hay un tercer número que pueda contradecir a los otros. El costo es una suma más cada vez, y el índice de las reservas abiertas la mantiene pequeña.

## Ejemplos

Copia `tests/test_stock.py` otra vez y borra desde `def test_a_repeated_request_changes_the_stock_once` hasta el final. En `app/stock.py`, importa `func` de `sqlalchemy`, y `Product`, `Reservation` y `Warehouse` de `app.models`. Añade esta función encima de `change_balance`:

```python
def reserved_units(session: Session, product: int, warehouse: int) -> int:
    return session.scalar(select(func.coalesce(func.sum(Reservation.quantity), 0)).filter_by(
        product_id=product, warehouse_id=warehouse, state=rules.OPEN))
```

Dentro de `change_balance`, el `0` de la regla se convierte en el número real. Ahora las ventas, las transferencias y las correcciones respetan las reservas, con un solo cambio:

```python
    after = rules.balance_after(balance, reserved_units(session, product, warehouse), change, sku, code)
```

Para apartar unidades, pregunta a la misma regla si podrían salir y registra la promesa en lugar del cambio:

```python
def reserve(engine: Engine, sku: str, warehouse: str, quantity: int, reference: str) -> dict:
    rules.check_units(quantity)
    with transaction(engine) as session:
        place = {"product_id": product_id(session, sku), "warehouse_id": warehouse_id(session, warehouse)}
        balance = read_balance(session, *place.values())
        # The balance does not change. The rule only says whether these units could leave.
        rules.balance_after(balance, reserved_units(session, *place.values()), -quantity, sku, warehouse)
        number = session.scalar(insert(Reservation).values(
            **place, quantity=quantity, reference=reference).returning(Reservation.id))
    return {"id": number, "sku": sku, "warehouse": warehouse, "quantity": quantity,
            "reference": reference, "state": rules.OPEN}
```

Después copia el final del `app/stock.py` del hito, desde `def read_reservation`. Las dos primeras funciones solo leen. La última es la tabla de estados en código:

```python
def close_reservation(engine: Engine, number: int, state: str) -> dict:
    """Release or deliver. The state is the protection against a repetition: only one request finds it open."""
    with transaction(engine) as session:
        found = read_reservation(session, number, lock=True)
        rules.check_open(found["state"])
        session.execute(update(Reservation).where(Reservation.id == number).values(state=state))
        if state == rules.DELIVERED:
            # From here on these units are not set aside any more, so they are available to leave.
            change_balance(session, found["sku"], found["warehouse"], -found["quantity"], rules.SALE)
        return found | {"state": state}
```

La próxima lección explica `lock=True`. En `app/routes.py`, añade la primera ruta y copia las tres últimas del hito, desde `@router.get("/reservations/{id}"` hasta el final:

```python
@router.post("/reservations", status_code=201, response_model=schemas.Reservation, responses=refusals(404, 409, 422))
def reserve(body: schemas.NewReservation, database: Database) -> dict:
    return stock.reserve(database, **body.model_dump())
```

```bash
python -m pytest -q
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/call.py POST /reservations sku=LAMP-E27 warehouse=NORTH quantity=20 reference=ORDER-7
python tools/call.py GET /products/LAMP-E27/balances
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
```

## Resultados esperados

Las 92 pruebas pasan. Reinicia el servicio antes de los tres últimos comandos. Ejecutado en Linux con PostgreSQL 17 en Docker:

```text
201 {"sku":"LAMP-E27","warehouse":"NORTH","quantity":20,"reference":"ORDER-7","id":1,"state":"open"}
200 {"sku":"LAMP-E27","balances":[{"warehouse":"NORTH","quantity":25,"available":5},{"warehouse":"SOUTH","quantity":0,"available":0}]}
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"5 units of LAMP-E27 are available in NORTH.","available":5}
```

El estante tiene 25, y quien vende puede ofrecer 5. Este es el ejemplo con el que el recorrido en papel de M02 encontró un hueco en los pasos de un retiro.

## Errores comunes

Sacar las unidades del saldo al apartarlas: el estante y el sistema no coinciden hasta el viernes, y liberar exige un movimiento inventado. Dos columnas, `is_released` y `is_delivered`: permiten que las dos sean verdaderas, y un solo `state` no. Borrar una reserva cerrada: nadie puede decir qué pasó con el pedido.

## Seguridad

`reference` guarda el número de un pedido, nunca el nombre ni el teléfono del cliente. El esquema lo dice en el contrato, pero no puede comprobarlo. Si alguien escribe un nombre ahí, llega a todas las copias de seguridad.

## Actividad guiada

1. Completa la respuesta de cada operación para cada estado y demuestra dos celdas con `tools/call.py`:

| Estado ahora | Liberar | Entregar |
|---|---|---|
| `open` | | |
| `released` | | |
| `delivered` | | |

2. En `close_reservation`, mueve debajo del `if` la línea que actualiza el estado. Predice qué responde una entrega de 20 con 25 en el estante y después ejecuta las pruebas. Deshazlo.
3. El Norte tiene 25 lámparas, 20 de ellas apartadas. Alguien cuenta el estante y encuentra solo 19. ¿Qué responde el servicio a una corrección de -6? ¿Está bien? Di qué debe hacer la persona y registra la elección.
4. Tu `docs/api.md` le dice al cliente que recibe `reservation-closed` que lea la reserva otra vez. ¿Qué dos cosas de hoy mejoran ese consejo? Corrige la página.

Compara con la [respuesta](../answers/README.es.md#reservas).

## Resumen

Enumera los estados y los cambios válidos, y rechaza todo lo demás con el estado actual en la respuesta. Las unidades apartadas siguen en el saldo y no están disponibles, para ningún tipo de salida.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Transferencias y transacciones](../transfers-and-transactions/README.es.md) · [Siguiente: Peticiones simultáneas](../simultaneous-requests/README.es.md)
