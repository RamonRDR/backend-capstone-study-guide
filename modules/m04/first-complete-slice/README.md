# The First Complete Slice

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Deliver one operation from the route to the table with its test

## Prerequisites

[Changing a Table in Use](../../m03/changing-a-table-in-use/README.md), with your Stockhouse at milestone 0.2, the sample data loaded and all the tests passing.

## Concepts

Compare R1, "record products and warehouses", with the operations of your `docs/api.md`. No operation does it. Until today, a product entered only through `python -m app.seed`. The walkthrough of M02 missed the hole because no story began with a product that does not exist yet.

It is also a good first slice: one operation, from the request to the table, with its test. It has little business in it, so you can look at the path that every other operation will follow:

| File | Its part in `POST /products` |
|---|---|
| `schemas.py` | Says what a valid body looks like |
| `routes.py` | Receives the request and calls one function |
| `catalog.py` | Writes the row in one transaction, or refuses |
| `rules.py` | Holds the names of the refusals |
| `errors.py` | Turns each refusal into the error format of M02 |

How do you refuse a repeated `sku`? Asking "does it exist?" and then inserting leaves a gap between the two steps. Instead, insert at once and let the unique constraint decide: with `ON CONFLICT DO NOTHING`, no returned row means that the product was already there.

## Examples

Copy the finished files. The migration, the models and the schemas already bring the transfers, reservations and repeated requests of the next lessons:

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

In `app/rules.py`, delete everything from `def check_units` to the end. You will write that part in the next lesson, and today only the refusals stay. Then write the test first, in `tests/test_catalog.py`. The fixture `shop` is the service with the sample data:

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

Run `python -m pytest -q`. The five new cases fail, because the address does not exist. Now go up from the table. In `app/database.py`, import `Iterator` from `collections.abc`, `contextmanager` from `contextlib`, `Session` from `sqlalchemy.orm`, and also `InterfaceError` and `OperationalError` beside the other errors. Then add, below `READY` and below `build_engine`:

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

Create `app/catalog.py`:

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

And `app/routes.py`:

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

In `app/main.py`, import `add_errors` from `app.errors` and `router` from `app.routes`, and connect them right after the line `app = FastAPI(...)`. Copy also the first line of the file, the description of 0.3, from the milestone:

```python
    add_errors(app)
    app.include_router(router)
```

## Expected results

The end of the first run and of the last one:

```text
5 failed, 32 passed in 3.60s
37 passed in 3.71s
```

Start the service and open `http://127.0.0.1:8000/docs`. That page sends requests without any other tool. Send the same product twice, and the second answer is a refusal that you did not write in the route:

```json
{"type":"/problems/already-exists","title":"It already exists","status":409,"detail":"There is already a product PLUG-3."}
```

An address that does not exist now answers in the same format too. This was run on Linux with PostgreSQL 17 in Docker. Restart the service after each change of the code in this module.

## Common errors

"relation reservations does not exist", or `/ready` with 503: the migration 0003 was not applied. Every new test with 404: the router is not connected in `main.py`. "cannot import name": `rules.py` lost one of the six refusals. Building all the tables, then all the rules and then all the routes: for weeks nothing can be shown.

## Safety

The values of the body go to PostgreSQL as parameters of `insert`, never inside the text of the SQL. For now anyone who reaches the service can add a product. It listens only on your machine, and M05 decides who may do it.

## Guided activity

1. Deliver `POST /warehouses` in the same way: one test for a new warehouse and one for a repeated code, both failing first, and then the function and the route. The body has `code` and `name`.
2. A colleague prefers a `SELECT` first, an `INSERT` only when nothing was found, and the same refusal. Do your tests notice the difference? What does the second of two equal requests receive when both arrive together?
3. Add the two operations to `docs/api.md`, with a sentence that says why they arrived late.

Compare with the [answer](../answers/README.md#the-first-complete-slice).

## Summary

The first slice crosses every layer and does one small thing. Test first, let the constraint decide what is repeated, and raise a refusal that another file translates.

## Navigation

[Guide](../../../README.md) · [Next: Business Rules in One Place](../business-rules-in-one-place/README.md)
