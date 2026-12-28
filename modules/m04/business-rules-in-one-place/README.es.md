# Reglas de negocio en un solo lugar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Mantener las reglas fuera de rutas y consultas para probar cada una por separado

## Prerrequisitos

[La primera porción completa](../first-complete-slice/README.es.md), con las dos operaciones `POST` funcionando.

## Conceptos

"Lo que está disponible puede salir" servirá para una venta, una transferencia, una reserva y una entrega. Si cada ruta escribe su propio `if`, pronto una olvida las unidades apartadas. Si la regla vive en el SQL, necesitas una base de datos para probarla. Así que las reglas de las existencias tienen un archivo, `app/rules.py`, que recibe valores simples y devuelve un valor o un rechazo.

No toda comprobación es una regla. Pregunta qué necesita saber:

| La comprobación | Necesita saber | Lugar |
|---|---|---|
| La cantidad es un entero | El cuerpo | `schemas.py` |
| Una venta tiene al menos 1 unidad, y una corrección puede ser negativa | Qué es una venta | `rules.py` |
| 26 unidades no salen cuando hay 25 disponibles | Los números de ahora, recibidos como valores | `rules.py` |
| El saldo nunca es negativo, escriba quien escriba | La fila | La tabla, como última protección |

Un rechazo es una excepción llamada `NotEnoughUnits`, y no `HTTPException(409)`. La regla dice qué está mal con las existencias, y `errors.py` decide cómo lo dice HTTP. El costo es un archivo más que abrir cuando sigues una petición.

## Ejemplos

Trae las pruebas de las reglas y la regla completa de las capas. La segunda también rechaza un archivo de `app` que no tenga una línea en ella, así que crea `app/stock.py`, que por ahora tiene solo su descripción:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_rules.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_layers.py tests/
```

```python
"""What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
```

Ejecuta `python -m pytest -q tests/test_rules.py`: 18 fallos, uno por caso. Lee los casos antes que el código, porque son la especificación. Después añade al final de `app/rules.py`:

```python
def check_units(quantity: int) -> None:
    if quantity < 1:
        raise InvalidRequest("quantity", "The quantity must be at least 1.")


def change_for(reason: str, quantity: int) -> int:
    """Turn what the client says into the change of the balance."""
    if reason == CORRECTION:
        if quantity == 0:
            raise InvalidRequest("quantity", "A correction must change something.")
        return quantity
    check_units(quantity)
    return quantity if reason == PURCHASE else -quantity


def balance_after(balance: int, reserved: int, change: int, sku: str, warehouse: str) -> int:
    """Whatever leaves must be available, also in a correction: units set aside are not available."""
    available = balance - reserved
    if change < 0 and -change > available:
        raise NotEnoughUnits(f"{available} units of {sku} are available in {warehouse}.", available=available)
    return balance + change
```

`change_for` cierra una cuestión de M03, la compra de menos cinco: el cliente nunca elige el signo, salvo en una corrección.

## Resultados esperados

```text
FAILED tests/test_rules.py::test_a_closed_reservation_stays_closed[released]
FAILED tests/test_rules.py::test_a_closed_reservation_stays_closed[delivered]
2 failed, 16 passed in 0.04s
```

Las dos que quedan son tuyas. Mira el tiempo: dieciséis situaciones en pocas centésimas de segundo, sin servidor ni base de datos, mientras que solo los cinco casos de `POST /products` necesitaron cerca de un segundo. Ahora planta una violación, `from fastapi import HTTPException` en `rules.py`, y ejecuta `tests/test_layers.py`:

```text
E       AssertionError: assert ['fastapi.HTT...n', 'fastapi'] == []
FAILED tests/test_layers.py::test_a_layer_does_not_know_the_forbidden_ones[rules.py]
1 failed, 11 passed in 0.04s
```

Quita la línea. Esto se ejecutó en Linux con PostgreSQL 17 en Docker.

## Errores comunes

Una regla que lee el saldo por su cuenta: entonces necesita una sesión, y su prueba, una base de datos. Repetir `ge=1` para la cantidad en el esquema: una corrección puede ser negativa, así que el esquema tendría que conocer el motivo. Un rechazo que devuelve `False`: quien llama olvida mirarlo, y una excepción no se puede olvidar.

## Seguridad

Una regla en un solo lugar también es una regla que alguien puede revisar. El texto de un rechazo va al cliente, así que contiene solo lo que el cliente puede saber: aquí, el código que se envió y la cantidad disponible.

## Actividad guiada

1. Escribe `check_open(state)` hasta que pasen los dos casos. Una reserva solo puede cerrarse desde `open`, y el rechazo lleva el `state` actual.
2. No existe ninguna prueba para `check_transfer(origin, destination, quantity)`. Toma los rechazos de una transferencia en `docs/acceptance.md`, elige los que no necesitan base de datos, escribe su prueba y después la función. El campo equivocado debe nombrarse.
3. En `balance_after`, cambia `-change > available` por `-change >= available` y predice qué casos fallan. Deshazlo, usa `available = balance` y predice otra vez.
4. ¿Dónde va cada una: "la `reference` tiene como máximo 40 caracteres", "una entrega necesita una reserva abierta", "el almacén existe"?

Compara con la [respuesta](../answers/README.es.md#reglas-de-negocio-en-un-solo-lugar).

## Resumen

Las reglas reciben valores y responden con un valor o un rechazo. Conocen las existencias, y no HTTP ni SQL. Por eso cada una se puede probar sola, en casi nada de tiempo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: La primera porción completa](../first-complete-slice/README.es.md) · [Siguiente: Registrar movimientos](../recording-movements/README.es.md)
