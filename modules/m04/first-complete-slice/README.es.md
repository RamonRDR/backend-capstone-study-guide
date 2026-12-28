# La primera porción completa

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Entregar una operación de la ruta a la tabla, con su prueba

## Prerrequisitos

[Cambiar una tabla en uso](../../m03/changing-a-table-in-use/README.es.md), con tu Stockhouse en el hito 0.2, los datos de ejemplo cargados y todas las pruebas pasando.

## Conceptos

Compara R1, "registrar productos y almacenes", con las operaciones de tu `docs/api.md`. Ninguna operación lo hace. Hasta hoy, un producto solo entraba con `python -m app.seed`. El recorrido en papel de M02 no vio el hueco, porque ninguna historia empezaba con un producto que todavía no existe.

También es una buena primera porción: una operación, de la petición a la tabla, con su prueba. Tiene poca regla de negocio, así que puedes mirar el camino que seguirán todas las demás operaciones:

| Archivo | Su parte en `POST /products` |
|---|---|
| `schemas.py` | Dice cómo es un cuerpo válido |
| `routes.py` | Recibe la petición y llama a una función |
| `catalog.py` | Escribe la fila en una transacción, o rechaza |
| `rules.py` | Guarda los nombres de los rechazos |
| `errors.py` | Convierte cada rechazo en el formato de error de M02 |

¿Cómo rechazas un `sku` repetido? Preguntar "¿ya existe?" y después insertar deja un hueco entre los dos pasos. En su lugar, inserta directamente y deja que decida la restricción de unicidad: con `ON CONFLICT DO NOTHING`, si no vuelve ninguna fila, el producto ya estaba.

## Ejemplos

Copia los archivos terminados. La migración, los modelos y los esquemas ya traen las transferencias, las reservas y las peticiones repetidas de las próximas lecciones:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.3/migrations/versions/0003_transfers_and_reservations.py migrations/versions/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/models.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/schemas.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/errors.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/rules.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/conftest.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_database.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_service.py tests/
python -m alembic upgrade head
```

En `app/rules.py`, borra todo desde `def check_units` hasta el final. Escribirás esa parte en la próxima lección, y hoy quedan solo los rechazos. Después escribe primero la prueba, en `tests/test_catalog.py`. La fixture `shop` es el servicio con los datos de ejemplo:

```python
import pytest


def test_a_new_product(shop):
    body = {"sku": "PLUG-3", "name": "Plug, 3 pins"}
    response = shop.post("/products", json=body)
    assert (response.status_code, response.json()) == (201, body)


@pytest.mark.parametrize(("path", "body"), [("/products", {"sku": "LAMP-E27", "name": "Again"})])
def test_a_code_never_repeats(shop, path, body):
    response = shop.post(path, json=body)
    assert (response.status_code, response.json()["type"]) == (409, "/problems/already-exists")


@pytest.mark.parametrize("body", [{"sku": "lamp e27", "name": "Lamp"}, {"sku": "LAMP-1", "name": ""}, {"sku": "LAMP-1"}])
def test_a_wrong_product(shop, body):
    response = shop.post("/products", json=body)
    assert (response.status_code, response.json()["type"]) == (422, "/problems/invalid-request")
```

Ejecuta `python -m pytest -q`. Los cinco casos nuevos fallan, porque la dirección no existe. Ahora sube desde la tabla. En `app/database.py`, importa `Iterator` de `collections.abc`, `contextmanager` de `contextlib`, `Session` de `sqlalchemy.orm` y también `InterfaceError` y `OperationalError` junto a los otros errores. Después añade, debajo de `READY` y debajo de `build_engine`:

```python
class Unavailable(Exception):
    """PostgreSQL did not answer, or gave up. Nothing was changed, and trying again later may work."""


@contextmanager
def transaction(engine: Engine) -> Iterator[Session]:
    """Everything inside happens, or nothing does. An exception undoes it."""
    try:
        with Session(engine) as session, session.begin():
            yield session
    except (OperationalError, InterfaceError) as error:
        raise Unavailable from error
```

Crea `app/catalog.py`:

```python
"""Products and warehouses: record them, find them and list them."""
from sqlalchemy import Engine
from sqlalchemy.dialects.postgresql import insert

from app.database import transaction
from app.models import Product
from app.rules import AlreadyExists


def add_product(engine: Engine, sku: str, name: str) -> dict:
    with transaction(engine) as session:
        # Asking first and inserting later would let two equal requests pass together.
        new = insert(Product).values(sku=sku, name=name).on_conflict_do_nothing(index_elements=["sku"])
        if session.scalar(new.returning(Product.id)) is None:
            raise AlreadyExists(f"There is already a product {sku}.")
    return {"sku": sku, "name": name}
```

Y `app/routes.py`:

```python
"""The operations of docs/api.md. A route reads the request, calls one function and gives its answer."""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request

from app import catalog, schemas


def engine_of(request: Request) -> Any:
    return request.app.state.engine


Database = Annotated[Any, Depends(engine_of)]
router = APIRouter()


@router.post("/products", status_code=201, response_model=schemas.Product)
def add_product(body: schemas.Product, database: Database) -> dict:
    return catalog.add_product(database, **body.model_dump())
```

En `app/main.py`, importa `add_errors` de `app.errors` y `router` de `app.routes` y conéctalos justo después de la línea `app = FastAPI(...)`. Copia también del hito la primera línea del archivo, la descripción de 0.3:

```python
    add_errors(app)
    app.include_router(router)
```

## Resultados esperados

El final de la primera ejecución y de la última:

```text
5 failed, 32 passed in 3.60s
37 passed in 3.71s
```

Inicia el servicio y abre `http://127.0.0.1:8000/docs`. Esa página envía peticiones sin otra herramienta. Envía el mismo producto dos veces, y la segunda respuesta es un rechazo que no escribiste en la ruta:

```json
{"type":"/problems/already-exists","title":"It already exists","status":409,"detail":"There is already a product PLUG-3."}
```

Una dirección que no existe ahora también responde con el mismo formato. Esto se ejecutó en Linux con PostgreSQL 17 en Docker. Reinicia el servicio después de cada cambio del código en este módulo.

## Errores comunes

"relation reservations does not exist", o `/ready` con 503: no se aplicó la migración 0003. Todas las pruebas nuevas con 404: el router no está conectado en `main.py`. "cannot import name": `rules.py` perdió uno de los seis rechazos. Hacer todas las tablas, después todas las reglas y después todas las rutas: durante semanas no hay nada que mostrar.

## Seguridad

Los valores del cuerpo van a PostgreSQL como parámetros de `insert`, nunca dentro del texto del SQL. Por ahora, cualquiera que llegue al servicio puede añadir un producto. Escucha solo en tu máquina, y M05 decide quién puede hacerlo.

## Actividad guiada

1. Entrega `POST /warehouses` del mismo modo: una prueba para un almacén nuevo y otra para un código repetido, las dos fallando primero, y después la función y la ruta. El cuerpo tiene `code` y `name`.
2. Una persona del equipo prefiere un `SELECT` antes, un `INSERT` solo cuando no se encontró nada, y el mismo rechazo. ¿Tus pruebas notan la diferencia? ¿Qué recibe la segunda de dos peticiones iguales que llegan juntas?
3. Añade las dos operaciones a `docs/api.md`, con una frase que diga por qué llegaron tarde.

Compara con la [respuesta](../answers/README.es.md#la-primera-porción-completa).

## Resumen

La primera porción atraviesa todas las capas y hace una cosa pequeña. Prueba primero, deja que la restricción decida qué está repetido y lanza un rechazo que otro archivo traduce.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Reglas de negocio en un solo lugar](../business-rules-in-one-place/README.es.md)
