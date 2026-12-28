# Permission on Each Operation

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Protect every operation by role and prove that a new route is not left open

## Prerequisites

[Adding Login to the Service](../adding-login/README.md), with the login working and your change undone. To review roles, see [scopes and roles](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/scopes-and-roles/README.md).

## Concepts

You protected `/logout` by writing `dependencies=[Depends(someone)]` in its route. You could repeat that in 11 other routes. The danger is the next one, which someone writes in a hurry. When the protection must be remembered, forgetting it leaves a door open, and nothing looks broken.

So turn the default around. One router, `private`, asks for a token in every route. Another one, `public`, holds the few that are open on purpose. To open something, someone must now write the word `public`. A test then reads the contract and tries every operation without a token.

Two refusals are different for the client:

- **401:** the service does not know who you are. Log in and try again.
- **403:** it knows who you are, and the answer is no. Logging in again changes nothing.

Where does each rule live? "Only managers add products" is about the whole route, so the route declares it. "Only managers correct" depends on the `reason` in the body, so it is a rule of the business and goes to `app/rules.py`.

## Examples

Start with the tests. At the top of `tests/test_access.py`, add the import and the list. Put the two tests at the end:

```python
import re

OPEN_ON_PURPOSE = {("GET", "/health"), ("GET", "/ready"), ("POST", "/login")}


def test_no_operation_is_open_by_accident(client):
    """It reads the list from the contract, so a route that someone adds tomorrow is also tried."""
    closed = 0
    for path, methods in client.get("/openapi.json").json()["paths"].items():
        for method in methods:
            if (method.upper(), path) in OPEN_ON_PURPOSE:
                continue
            for headers in ({}, {"Authorization": "Bearer wrong"}):
                response = client.request(method, re.sub(r"{\w+}", "1", path), headers=headers)
                assert response.status_code == 401, (method, path)
            closed += 1
    assert closed == 12


def test_only_a_manager_corrects(shop, as_seller):
    correction = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "correction", "quantity": -1}
    assert shop.post("/movements", json=correction, headers=as_seller).status_code == 403
    assert shop.post("/movements", json=correction).status_code == 201
```

Run them and see both fail. Then, in `app/rules.py`, write the rule:

```python
def check_manager(role: str) -> None:
    if role != MANAGER:
        raise NotAllowed("Only a manager may do this.")


def check_reason(role: str, reason: str) -> None:
    """Sellers buy and sell. A correction changes the number without a customer or a supplier."""
    if reason == CORRECTION:
        check_manager(role)
```

In `app/stock.py`, import `Person` from `app.access`. Only the beginning of `record_movement` changes:

```python
def record_movement(engine: Engine, person: Person, sku: str, warehouse: str, reason: str, quantity: int,
                    key: str | None = None) -> dict:
    rules.check_reason(person.role, reason)
```

In `app/routes.py`, delete `router = APIRouter()` and put this after the function `someone`:

```python
Someone = Annotated[access.Person, Depends(someone)]


def only_a_manager(person: Someone) -> None:
    rules.check_manager(person.role)


MANAGERS = [Depends(only_a_manager)]
public = APIRouter()
# Every route of this router asks for a token, also the one that someone adds tomorrow.
private = APIRouter(dependencies=[Depends(someone)], responses=refusals(401))
```

Replace every `@router.` with `@private.`, and then `@private.post("/login"` with `@public.post("/login"`. These routes change more:

```python
@private.post("/logout", status_code=204)

# add_product, and the same two changes in add_warehouse
@private.post("/products", status_code=201, response_model=schemas.Product, responses=refusals(403, 409, 422),
              dependencies=MANAGERS)

@private.post("/movements", status_code=201, response_model=schemas.RecordedMovement,
              responses=refusals(403, 404, 409, 422))
def record_movement(body: schemas.NewMovement, database: Database, person: Someone, key: Key = None) -> dict:
    return stock.record_movement(database, person, **body.model_dump(), key=key)
```

In `app/main.py`, import `private` and `public` in place of `router`, and include the two. Copy the tests of the rules, run everything, restart and try:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_rules.py tests/test_rules.py
python -m pytest -q
python call.py nobody GET /products
python call.py ana GET "/products?limit=1"
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-1
python call.py marina POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-1
python call.py marina POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=1
```

## Expected results

One old test fails: `test_without_the_database_the_refusal_has_the_same_format` expected 503 and received 401. It sends no token, so now nobody asks the database. The new behavior is right. In that test, add `headers={"Authorization": "Bearer any"}` to the request, and the result is `115 passed`. The requests, on Linux with PostgreSQL 17 in Docker:

```text
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"Log in first, and send the token."}
200 {"items":[{"sku":"CABLE-10","name":"Cable, 10 metres","quantity":65,"available":65}],"next":"CABLE-10"}
403 {"type":"/problems/not-allowed","title":"Not allowed","status":403,"detail":"Only a manager may do this."}
201 {"id":10,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"correction","balance":24}
201 {"id":11,"sku":"LAMP-E27","warehouse":"NORTH","change":1,"reason":"correction","balance":25}
```

## Common errors

Answering 403 to someone without a token: the client does not learn that a login would help. Changing the 503 of the old test to 401 only to make it pass: then nothing tests the lost database any more. Reading the role from the body or from a header of the client: whoever wants to correct writes `manager`.

## Safety

The role is read from the database in each request, so a disabled person stops at once. This costs one short query, and it is the reason for the choice of the last lesson.

## Guided activity

Commit. Then someone on the team adds a quick report at the end of `app/routes.py`:

```python
@public.get("/sold")
def sold(database: Database) -> dict:
    return {"sold": 32}
```

1. Predict what `python -m pytest -q tests/test_access.py` says, and run it.
2. Change `public` to `private`. Is the test satisfied? What is it asking of you now?
3. Go back to `public` and write `include_in_schema=False` in the route. Predict and run. Then write a small test that closes this hole.

Remove the route `/sold` at the end, and compare with the [answer](../answers/README.md#permission-on-each-operation).

## Summary

Closed by default, open on purpose, and a test that asks the running contract. The route decides by role, and the rules decide when the answer depends on the body.

## Navigation

[Guide](../../../README.md) · [Previous: Adding Login to the Service](../adding-login/README.md) · [Next: Limiting What Comes In](../limiting-input/README.md)
