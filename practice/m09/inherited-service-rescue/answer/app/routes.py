"""The operations of docs/api.md. A route reads the request, calls one function and gives its answer."""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Path, Query, Request
from fastapi.security import HTTPBearer

from app import access, catalog, people, returns, rules, schemas, stock

DESCRIPTIONS = {401: "The token is missing, wrong or old", 403: "This person may not do it",
                404: "A code or a number does not exist", 409: "It does not fit the state of the stock now",
                422: "The request is not valid", 503: "The database does not answer"}


def refusals(*statuses: int) -> dict[int | str, dict[str, Any]]:
    """Name the refusals in the contract, with the media type that they really have."""
    schema = {"application/problem+json": {"schema": schemas.Problem.model_json_schema()}}
    return {status: {"description": DESCRIPTIONS[status], "content": schema} for status in (*statuses, 503)}


def engine_of(request: Request) -> Any:
    return request.app.state.engine


Database = Annotated[Any, Depends(engine_of)]
bearer = HTTPBearer(auto_error=False, description="The token of POST /login.")


def token_of(sent: Annotated[Any, Depends(bearer)]) -> str | None:
    return sent.credentials if sent else None


Token = Annotated[str | None, Depends(token_of)]


def someone(request: Request, database: Database, token: Token) -> access.Person:
    person = access.person_of(database, token)
    request.scope["user_id"] = person.id  # for the log, which keeps the number and never the name
    return person


Someone = Annotated[access.Person, Depends(someone)]


def only_a_manager(person: Someone) -> None:
    rules.check_manager(person.role)


LAST_ID = 2**31 - 1  # the largest number of an integer column
Limit = Annotated[int, Query(ge=1, le=100)]
After = Annotated[int | None, Query(ge=1, le=LAST_ID)]
Key = Annotated[str | None, Header(alias="Idempotency-Key", max_length=80, pattern=r"^[!-~]+$",
                                   description="The same value in each repetition of the same request.")]
Number = Annotated[int, Path(alias="id", ge=1, le=LAST_ID)]
SkuInPath = Annotated[schemas.Sku, Path()]
MANAGERS = [Depends(only_a_manager)]
public = APIRouter()
# Every route of this router asks for a token, also the one that someone adds tomorrow.
private = APIRouter(dependencies=[Depends(someone)], responses=refusals(401))


@public.post("/login", response_model=schemas.LoggedIn, responses=refusals(401, 422))
def login(body: schemas.Login, database: Database) -> dict:
    return access.login(database, **body.model_dump())


@private.post("/logout", status_code=204)
def logout(database: Database, token: Token) -> None:
    access.logout(database, token)


@private.post("/products", status_code=201, response_model=schemas.Product, responses=refusals(403, 409, 422),
              dependencies=MANAGERS)
def add_product(body: schemas.NewProduct, database: Database) -> dict:
    return catalog.add_product(database, **body.model_dump())


@private.post("/warehouses", status_code=201, response_model=schemas.Warehouse, responses=refusals(403, 409, 422),
              dependencies=MANAGERS)
def add_warehouse(body: schemas.NewWarehouse, database: Database) -> dict:
    return catalog.add_warehouse(database, **body.model_dump())


@private.get("/products", response_model=schemas.ProductPage, responses=refusals(422))
def list_products(database: Database, after: schemas.Sku | None = None, limit: Limit = 50) -> dict:
    """In the order of the codes. Send the value of "next" as "after" to receive the next page."""
    return catalog.list_products(database, after, limit)


@private.get("/products/search", response_model=schemas.ProductNames, responses=refusals(422))
def search_products(name: Annotated[str, Query(min_length=1, max_length=200)], database: Database) -> dict:
    return catalog.search_products(database, name)


@private.get("/products/{sku}/balances", response_model=schemas.Balances, responses=refusals(404, 422))
def list_balances(sku: SkuInPath, database: Database) -> dict:
    return catalog.list_balances(database, sku)


@private.get("/products/{sku}/movements", response_model=schemas.MovementPage, response_model_exclude_unset=True,
             responses=refusals(404, 422))
def list_movements(sku: SkuInPath, database: Database, person: Someone, after: After = None, limit: Limit = 50) -> dict:
    """The newest first. Send the value of "next" as "after" to receive the next page."""
    return catalog.list_movements(database, person.role, sku, after, limit)


@private.post("/movements", status_code=201, response_model=schemas.RecordedMovement,
              responses=refusals(403, 404, 409, 422))
def record_movement(body: schemas.NewMovement, database: Database, person: Someone, key: Key = None) -> dict:
    return stock.record_movement(database, person, **body.model_dump(), key=key)


@private.post("/transfers", status_code=201, response_model=schemas.RecordedTransfer, responses=refusals(404, 409, 422))
def transfer(body: schemas.NewTransfer, database: Database, person: Someone, key: Key = None) -> dict:
    return stock.transfer(database, person, **body.model_dump(), key=key)


@private.post("/returns", status_code=201, response_model=schemas.RecordedReturn, responses=refusals(404, 409, 422))
def record_return(body: schemas.NewReturn, database: Database, person: Someone) -> dict:
    return returns.record_return(database, person, **body.model_dump())


@private.get("/returns", response_model=schemas.ReturnPage, responses=refusals(422))
def list_returns(database: Database, after: After = None, limit: Limit = 50) -> dict:
    """The newest first. Send the value of "next" as "after" to receive the next page."""
    return returns.list_returns(database, after, limit)


@private.get("/people", response_model=schemas.People, responses=refusals(403), dependencies=MANAGERS)
def list_people(database: Database) -> dict:
    return people.list_people(database)


@private.post("/reservations", status_code=201, response_model=schemas.Reservation, responses=refusals(404, 409, 422))
def reserve(body: schemas.NewReservation, database: Database, person: Someone, key: Key = None) -> dict:
    return stock.reserve(database, person, **body.model_dump(), key=key)


@private.get("/reservations/{id}", response_model=schemas.Reservation, responses=refusals(404, 422))
def find_reservation(number: Number, database: Database) -> dict:
    return stock.find_reservation(database, number)


@private.post("/reservations/{id}/release", response_model=schemas.Reservation, responses=refusals(404, 409, 422))
def release(number: Number, database: Database, person: Someone) -> dict:
    return stock.close_reservation(database, person, number, rules.RELEASED)


@private.post("/reservations/{id}/deliver", response_model=schemas.Reservation, responses=refusals(404, 409, 422))
def deliver(number: Number, database: Database, person: Someone) -> dict:
    """The units leave, and the history receives a sale."""
    return stock.close_reservation(database, person, number, rules.DELIVERED)
