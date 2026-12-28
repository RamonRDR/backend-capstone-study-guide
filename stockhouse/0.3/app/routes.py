"""The operations of docs/api.md. A route reads the request, calls one function and gives its answer."""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Path, Query, Request

from app import catalog, rules, schemas, stock

DESCRIPTIONS = {404: "A code or a number does not exist", 409: "It does not fit the state of the stock now",
                422: "The request is not valid", 503: "The database does not answer"}


def refusals(*statuses: int) -> dict[int | str, dict[str, Any]]:
    """Name the refusals in the contract, with the media type that they really have."""
    schema = {"application/problem+json": {"schema": schemas.Problem.model_json_schema()}}
    return {status: {"description": DESCRIPTIONS[status], "content": schema} for status in (*statuses, 503)}


def engine_of(request: Request) -> Any:
    return request.app.state.engine


Database = Annotated[Any, Depends(engine_of)]
Limit = Annotated[int, Query(ge=1, le=100)]
Key = Annotated[str | None, Header(alias="Idempotency-Key", min_length=1, max_length=80,
                                   description="The same value in each repetition of the same request.")]
Number = Annotated[int, Path(alias="id")]
router = APIRouter()


@router.post("/products", status_code=201, response_model=schemas.Product, responses=refusals(409, 422))
def add_product(body: schemas.Product, database: Database) -> dict:
    return catalog.add_product(database, **body.model_dump())


@router.post("/warehouses", status_code=201, response_model=schemas.Warehouse, responses=refusals(409, 422))
def add_warehouse(body: schemas.Warehouse, database: Database) -> dict:
    return catalog.add_warehouse(database, **body.model_dump())


@router.get("/products", response_model=schemas.ProductPage, responses=refusals(422))
def list_products(database: Database, after: str | None = None, limit: Limit = 50) -> dict:
    """In the order of the codes. Send the value of "next" as "after" to receive the next page."""
    return catalog.list_products(database, after, limit)


@router.get("/products/{sku}/balances", response_model=schemas.Balances, responses=refusals(404, 422))
def list_balances(sku: str, database: Database) -> dict:
    return catalog.list_balances(database, sku)


@router.get("/products/{sku}/movements", response_model=schemas.MovementPage, responses=refusals(404, 422))
def list_movements(sku: str, database: Database, after: int | None = None, limit: Limit = 50) -> dict:
    """The newest first. Send the value of "next" as "after" to receive the next page."""
    return catalog.list_movements(database, sku, after, limit)


@router.post("/movements", status_code=201, response_model=schemas.RecordedMovement, responses=refusals(404, 409, 422))
def record_movement(body: schemas.NewMovement, database: Database, key: Key = None) -> dict:
    return stock.record_movement(database, **body.model_dump(), key=key)


@router.post("/transfers", status_code=201, response_model=schemas.RecordedTransfer, responses=refusals(404, 409, 422))
def transfer(body: schemas.NewTransfer, database: Database, key: Key = None) -> dict:
    return stock.transfer(database, **body.model_dump(), key=key)


@router.post("/reservations", status_code=201, response_model=schemas.Reservation, responses=refusals(404, 409, 422))
def reserve(body: schemas.NewReservation, database: Database, key: Key = None) -> dict:
    return stock.reserve(database, **body.model_dump(), key=key)


@router.get("/reservations/{id}", response_model=schemas.Reservation, responses=refusals(404, 422))
def find_reservation(number: Number, database: Database) -> dict:
    return stock.find_reservation(database, number)


@router.post("/reservations/{id}/release", response_model=schemas.Reservation, responses=refusals(404, 409, 422))
def release(number: Number, database: Database) -> dict:
    return stock.close_reservation(database, number, rules.RELEASED)


@router.post("/reservations/{id}/deliver", response_model=schemas.Reservation, responses=refusals(404, 409, 422))
def deliver(number: Number, database: Database) -> dict:
    """The units leave, and the history receives a sale."""
    return stock.close_reservation(database, number, rules.DELIVERED)
