# Limitar lo que entra

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Definir límites de tamaño, rango y campos desconocidos y rechazar el resto con un error útil

## Prerrequisitos

[Permiso en cada operación](../permission-on-each-operation/README.es.md), con las pruebas pasando y el servicio reiniciado.

## Conceptos

El inicio de sesión dice quién llama. No dice que lo que envía tenga sentido. Quien tiene permiso también mantiene una tecla pulsada demasiado tiempo, y un programa también tiene defectos. Sin límites, quien dice "no" primero es PostgreSQL, y su queja se convierte en un 500: "el servicio se rompió", cuando la verdad es "tu petición está mal".

Comprueba cada entrada de cuatro formas:

| Pregunta | Límite en Stockhouse |
|---|---|
| ¿Qué tamaño tiene el cuerpo? | 16 KiB, rechazado antes de leerlo |
| ¿Qué tamaño tiene el número? | 1000000 de unidades en una petición |
| ¿Qué caracteres puede tener un texto? | Un patrón para los códigos, y ningún carácter de control en los nombres |
| ¿Conocemos este campo? | Un campo desconocido se rechaza |

El último parece severo. Pero si un cliente envía `discount` y el servicio lo ignora en silencio, ese cliente cree en un descuento que nunca existió. El costo de rechazar es que un servicio antiguo rechaza a un cliente más nuevo que envía más campos. Antes de 1.0, con un solo cliente, vale la pena.

## Ejemplos

Primero rompe tu servicio. Guarda esto como `strange.py`:

```python
"""Send strange values to your own service, and show only the end of each answer."""
from call import log_in, send

token = log_in("marina")
sale = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 1}
cases = {
    "13 digits": ("POST", "/movements", sale | {"reason": "purchase", "quantity": 10**12}),
    "a NUL in the code": ("POST", "/movements", sale | {"sku": "LAMP\x00"}),
    "a NUL in the address": ("GET", "/products/LAMP%00/balances", None),
    "an unknown field": ("POST", "/movements", sale | {"discount": 5}),
    "a number between quotes": ("POST", "/movements", sale | {"quantity": "1"}),
    "a body of 100 kB": ("POST", "/movements", sale | {"note": "x" * 100_000}),
}
for name, (method, path, body) in cases.items():
    status, answer = send(method, path, body, token)
    print(f"{name}: {status} {answer[-90:]}")
```

Ejecuta `python strange.py` y guarda el resultado. Después copia los límites y lee el principio de `app/schemas.py`:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/app/schemas.py app/schemas.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_limits.py tests/test_limits.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_stock.py tests/test_stock.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_layers.py tests/test_layers.py
```

```python
MOST = 1_000_000  # more than any shelf of Lumen holds, and far from the limit of the column


class Body(BaseModel):
    """What a client sends. An unknown field is an error, and "10" is not the number 10."""
    model_config = ConfigDict(extra="forbid", strict=True)
```

Lo que entra ahora hereda de `Body`, y lo que sale no. El tamaño del cuerpo necesita otro lugar, antes de la lectura. Crea `app/limits.py`:

```python
"""Refuse a body that is too large before reading it."""
from starlette.types import ASGIApp, Receive, Scope, Send

from app.errors import problem

LARGEST = 16 * 1024


class BodyLimit:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        refusal = None
        if scope["type"] == "http":
            headers = dict(scope["headers"])
            if b"transfer-encoding" in headers:
                refusal = problem("length-required", 411, "The size is missing", "Send the header Content-Length.")
            elif int(headers.get(b"content-length", b"0")) > LARGEST:
                refusal = problem("too-large", 413, "The body is too large", f"The limit is {LARGEST} bytes.")
        await (refusal or self.app)(scope, receive, send)
```

En `app/main.py`, importa `BodyLimit` y escribe `app.add_middleware(BodyLimit)` antes de los routers. La dirección y las cabeceras también llevan valores. En `app/routes.py`, cambia `Key` y `Number` y añade los otros tres:

```python
LAST_ID = 2**31 - 1  # the largest number of an integer column
After = Annotated[int | None, Query(ge=1, le=LAST_ID)]
Key = Annotated[str | None, Header(alias="Idempotency-Key", max_length=80, pattern=r"^[!-~]+$",
                                   description="The same value in each repetition of the same request.")]
Number = Annotated[int, Path(alias="id", ge=1, le=LAST_ID)]
SkuInPath = Annotated[schemas.Sku, Path()]
```

Úsalos en las funciones:

- `add_product` y `add_warehouse` reciben `schemas.NewProduct` y `schemas.NewWarehouse`.
- `list_balances` y `list_movements` reciben `sku: SkuInPath`, y `list_movements` también `after: After = None`.
- `list_products` recibe `after: schemas.Sku | None = None`.

## Resultados esperados

Antes, tres fallos del servicio y tres ventas en las que nadie debería confiar, en Linux con PostgreSQL 17 en Docker:

```text
13 digits: 500 Internal Server Error
a NUL in the code: 500 Internal Server Error
a NUL in the address: 500 Internal Server Error
an unknown field: 201 {"id":12,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":24}
a number between quotes: 201 {"id":13,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":23}
a body of 100 kB: 201 {"id":14,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":22}
```

Después, con el servicio reiniciado, cada 422 nombra el campo que hay que corregir:

```text
13 digits: 422 "errors":[{"field":"quantity","message":"Input should be less than or equal to 1000000"}]}
a NUL in the code: 422 ors":[{"field":"sku","message":"String should match pattern '^[A-Z0-9]+(-[A-Z0-9]+)*$'"}]}
a NUL in the address: 422 ors":[{"field":"sku","message":"String should match pattern '^[A-Z0-9]+(-[A-Z0-9]+)*$'"}]}
an unknown field: 422 ed in errors.","errors":[{"field":"discount","message":"Extra inputs are not permitted"}]}
a number between quotes: 422 d in errors.","errors":[{"field":"quantity","message":"Input should be a valid integer"}]}
a body of 100 kB: 413 -large","title":"The body is too large","status":413,"detail":"The limit is 16384 bytes."}
```

La suite termina con `1 failed, 137 passed`. La que falla es `test_a_defect_of_the_service_says_nothing_about_itself`, y la próxima lección la repara. El historial también muestra `"by":null` en cada movimiento: el campo vino con el archivo copiado, y [Registrar quién lo hizo](../who-did-it/README.es.md) lo rellena.

## Errores comunes

Cortar un texto largo para que quepa: el cliente cree que todo se guardó. Poner el límite solo en la pantalla: la petición no necesita la pantalla. Esperar leer siempre el 413: con un cuerpo de varios megabytes, la conexión puede cerrarse mientras el cliente todavía envía, y ve un error de red.

## Seguridad

Envía valores extraños solo a tu propio servicio. El error nombra el campo y la regla, nunca el valor enviado, porque ese valor puede ser una contraseña en el campo equivocado.

## Actividad guiada

1. Predice el estado y quién rechaza (`limits.py`, `schemas.py`, `rules.py` o el inicio de sesión) y después prueba con `call.py`: marina compra 0 lámparas; marina compra 2000000; marina añade un producto con el `sku` en minúsculas; alguien sin sesión envía un movimiento con `discount=5`.
2. ¿Por qué "al menos 1" se queda en `rules.py`, si "como máximo 1000000" está en `schemas.py`?
3. Alguien escribe `Ana Souza, 555-0100` en el `reference` de una reserva. ¿Algún límite lo impide? ¿Qué harías?

Compara con la [respuesta](../answers/README.es.md#limitar-lo-que-entra). Borra `strange.py` y haz un commit.

## Resumen

Rómpelo primero y después da a cada entrada un tamaño, un rango, un conjunto de caracteres y una lista de campos conocidos. Rechaza pronto y nombra lo que hay que corregir.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Permiso en cada operación](../permission-on-each-operation/README.es.md) · [Siguiente: Secretos del servicio](../secrets-of-the-service/README.es.md)
