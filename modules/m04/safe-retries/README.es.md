# Reintentos seguros

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Aceptar la misma petición dos veces con una clave y cambiar las existencias una sola vez

## Prerrequisitos

[Peticiones simultáneas](../simultaneous-requests/README.es.md), con el bloqueo en su lugar, la pausa eliminada y todas las pruebas pasando.

## Conceptos

Ana vende 10 lámparas, y la red se cae antes de la respuesta. ¿Funcionó? Si Ana la envía otra vez y la primera había funcionado, salen 20 lámparas del sistema. Si no la envía, quizá no salió ninguna. El servicio tampoco puede adivinar: una segunda venta de 10 puede ser otro cliente.

Solo el cliente sabe si es la misma petición. Así que el cliente le da un nombre, una clave, en el encabezado `Idempotency-Key`, y repite la clave en la repetición. El servicio guarda la clave con la petición y su respuesta, en la tabla `request_keys`. Esto cierra la segunda pregunta abierta de M02.

| La clave llega | El servicio |
|---|---|
| Por primera vez | Hace el trabajo y guarda la respuesta |
| Otra vez, con la misma petición | No cambia nada y da la respuesta guardada |
| Otra vez, con una petición diferente | Rechaza con 422, `key-reused` |

El detalle que lo decide todo: la clave y el cambio entran en la misma transacción. O existen los dos o ninguno. Una petición rechazada también deshace su clave, así que se puede intentar otra vez cuando cambien las existencias.

El encabezado es opcional, para que una persona pueda usar el servicio a mano. El costo es que un cliente sin clave no tiene protección, y que la tabla crece. El nombre se conoce de otras API, y un [borrador del IETF](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) lo describe, pero todavía no es un estándar terminado.

## Ejemplos

Ahora copia el `tests/test_stock.py` completo del hito y no borres nada. Ejecútalo: fallan tres pruebas sobre claves. En `app/stock.py`, importa `Callable` de `collections.abc` y `RequestKey` de `app.models`. Después escribe `once` como la primera función:

```python
def once(session: Session, key: str | None, request: dict, work: Callable[[], dict]) -> dict:
    """Do the work, or give the saved answer when the same key was already used for the same request.

    The key enters in the same transaction as the change. A second request with the same key waits here
    until the first one ends. A refused request leaves no key behind, because everything is undone.
    """
    if key is None:
        return work()
    new = insert(RequestKey).values(key=key, request=request).on_conflict_do_nothing().returning(RequestKey.key)
    if session.scalar(new) is None:
        saved = session.execute(select(RequestKey.request, RequestKey.answer).where(RequestKey.key == key)).one()
        if saved.request != request:
            raise rules.KeyReused("This key was already used for a different request.")
        return saved.answer
    answer = work()
    session.execute(update(RequestKey).where(RequestKey.key == key).values(answer=answer))
    return answer
```

`record_movement` ahora entrega su trabajo a `once`, dentro de la transacción:

```python
def record_movement(engine: Engine, sku: str, warehouse: str, reason: str, quantity: int, key: str | None = None) -> dict:
    change = rules.change_for(reason, quantity)

    def work() -> dict:
        movement, balance = change_balance(session, sku, warehouse, change, reason)
        return {"id": movement, "sku": sku, "warehouse": warehouse, "change": change, "reason": reason, "balance": balance}

    with transaction(engine) as session:
        return once(session, key, {"movement": [sku, warehouse, reason, quantity]}, work)
```

Y la ruta recibe el encabezado. `Key` ya está definido al comienzo de `routes.py`:

```python
def record_movement(body: schemas.NewMovement, database: Database, key: Key = None) -> dict:
    return stock.record_movement(database, **body.model_dump(), key=key)
```

Ejecuta las pruebas, reinicia el servicio, empieza los datos otra vez y envía:

```bash
python tools/call.py POST /movements Idempotency-Key=till-1-0042 sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
python tools/call.py POST /movements Idempotency-Key=till-1-0042 sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
python tools/call.py POST /movements Idempotency-Key=till-1-0042 sku=LAMP-E27 warehouse=NORTH reason=sale quantity=9
python tools/call.py GET /products/LAMP-E27/balances
```

## Resultados esperados

Las 100 pruebas pasan. Ejecutado en Linux con PostgreSQL 17 en Docker:

```text
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
422 {"type":"/problems/key-reused","title":"The key belongs to another request","status":422,"detail":"This key was already used for a different request."}
200 {"sku":"LAMP-E27","balances":[{"warehouse":"NORTH","quantity":15,"available":15},{"warehouse":"SOUTH","quantity":0,"available":0}]}
```

Las dos primeras respuestas son iguales, incluso en el `id`: existe una venta. Cuando las dos llegan juntas, la segunda espera en la inserción de la clave hasta que termina la primera. Una prueba envía la misma clave 20 veces a la vez, y sale una lámpara.

## Errores comunes

Una clave nueva para cada intento: el servicio ve dos peticiones diferentes. La misma clave para todo el día: la segunda venta recibe la respuesta de la primera, o 422. Usar la hora como clave: dos cajas pueden elegir el mismo segundo. Guardar solo la clave y no la respuesta: el cliente sabe que funcionó, pero no cuántas unidades quedan.

## Seguridad

Una clave no es una contraseña y no demuestra nada sobre quién la envía. Aun así, quien repite la clave y el cuerpo de otra persona recibe su respuesta. Un cliente debe usar un valor difícil de adivinar, como un UUID. Las claves cortas de aquí solo son más fáciles de leer.

## Actividad guiada

1. Pierde una respuesta de verdad. En la ruta `record_movement`, guarda el resultado en `answer`, añade `__import__("time").sleep(11)` y solo entonces devuélvelo. El cliente se rinde después de 10 segundos. Vende 5 cables con la clave `till-1-0044` y mira el saldo de `CABLE-10`. Quita la pausa, reinicia y envía el mismo comando. Predice cada resultado.
2. En cada caso, ¿el cliente debe usar la misma clave o una nueva? Otro cliente de la tienda quiere las mismas 10 lámparas. La respuesta fue 503. La respuesta fue 409, y acaba de llegar una compra nueva. La respuesta fue 422 porque la cantidad era 0, y ahora está corregida.
3. Una persona del equipo quiere guardar la clave en su propia transacción, antes del trabajo, "para que nunca se pierda". ¿Qué pasa si el servicio se detiene entre las dos?
4. Dale la clave también a `transfer` y `reserve` y a sus rutas. Escribe la decisión 0005 y cierra la pregunta en `docs/api.md`. ¿Por qué liberar y entregar no necesitan clave?

Compara con la [respuesta](../answers/README.es.md#reintentos-seguros). Para la idea general, mira [claves de idempotencia](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m04/idempotency-keys/README.es.md).

## Resumen

El cliente le da un nombre a la petición, y el servicio recuerda el nombre y la respuesta en la misma transacción que el cambio. Así una repetición es inofensiva, y un rechazo se puede intentar otra vez.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Peticiones simultáneas](../simultaneous-requests/README.es.md) · [Siguiente: Listas e informes](../lists-and-reports/README.es.md)
