# Limiting What Comes In

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Set limits for size, range and unknown fields and refuse the rest with a useful error

## Prerequisites

[Permission on Each Operation](../permission-on-each-operation/README.md), with the tests passing and the service restarted.

## Concepts

The login says who is calling. It does not say that what they send makes sense. A person with permission also holds a key down too long, and a program also has defects. Without limits, the first one to say "no" is PostgreSQL, and its complaint becomes a 500: "the service broke", when the truth is "your request is wrong".

Check each input in four ways:

| Question | Limit in Stockhouse |
|---|---|
| How large is the body? | 16 KiB, refused before it is read |
| How large is the number? | 1000000 units in one request |
| Which characters may a text have? | A pattern for codes, and no control characters in names |
| Do we know this field? | An unknown field is refused |

The last one looks severe. But if a client sends `discount` and the service ignores it in silence, that client believes in a discount that never happened. The cost of refusing is that an old service refuses a newer client that sends more. Before 1.0, with one client, it is a good trade.

## Examples

First break your service. Save this as `strange.py`:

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

Run `python strange.py` and keep the result. Then copy the limits and read the top of `app/schemas.py`:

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

What enters now inherits from `Body`, and what leaves does not. The size of the body needs another place, before the reading. Create `app/limits.py`:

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

In `app/main.py`, import `BodyLimit` and write `app.add_middleware(BodyLimit)` before the routers. The address and the headers also carry values. In `app/routes.py`, change `Key` and `Number`, and add the other three:

```python
LAST_ID = 2**31 - 1  # the largest number of an integer column
After = Annotated[int | None, Query(ge=1, le=LAST_ID)]
Key = Annotated[str | None, Header(alias="Idempotency-Key", max_length=80, pattern=r"^[!-~]+$",
                                   description="The same value in each repetition of the same request.")]
Number = Annotated[int, Path(alias="id", ge=1, le=LAST_ID)]
SkuInPath = Annotated[schemas.Sku, Path()]
```

Use them in the functions:

- `add_product` and `add_warehouse` receive `schemas.NewProduct` and `schemas.NewWarehouse`.
- `list_balances` and `list_movements` receive `sku: SkuInPath`, and `list_movements` also `after: After = None`.
- `list_products` receives `after: schemas.Sku | None = None`.

## Expected results

Before, three failures of the service and three sales that nobody should trust, on Linux with PostgreSQL 17 in Docker:

```text
13 digits: 500 Internal Server Error
a NUL in the code: 500 Internal Server Error
a NUL in the address: 500 Internal Server Error
an unknown field: 201 {"id":12,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":24}
a number between quotes: 201 {"id":13,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":23}
a body of 100 kB: 201 {"id":14,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":22}
```

After, with the service restarted, each 422 names the field to correct:

```text
13 digits: 422 "errors":[{"field":"quantity","message":"Input should be less than or equal to 1000000"}]}
a NUL in the code: 422 ors":[{"field":"sku","message":"String should match pattern '^[A-Z0-9]+(-[A-Z0-9]+)*$'"}]}
a NUL in the address: 422 ors":[{"field":"sku","message":"String should match pattern '^[A-Z0-9]+(-[A-Z0-9]+)*$'"}]}
an unknown field: 422 ed in errors.","errors":[{"field":"discount","message":"Extra inputs are not permitted"}]}
a number between quotes: 422 d in errors.","errors":[{"field":"quantity","message":"Input should be a valid integer"}]}
a body of 100 kB: 413 -large","title":"The body is too large","status":413,"detail":"The limit is 16384 bytes."}
```

The suite ends with `1 failed, 137 passed`. The one that fails is `test_a_defect_of_the_service_says_nothing_about_itself`, and the next lesson repairs it. The history also shows `"by":null` in each movement: the field came with the copied file, and [Recording Who Did It](../who-did-it/README.md) fills it.

## Common errors

Cutting a long text to make it fit: the client believes that everything was saved. Putting the limit only in the screen: the request does not need the screen. Expecting to always read the 413: with a body of several megabytes, the connection may close while the client is still sending, and it sees a network error.

## Safety

Send strange values only to your own service. The error names the field and the rule, never the value that was sent, because that value may be a password in the wrong field.

## Guided activity

1. Predict the status and who refuses (`limits.py`, `schemas.py`, `rules.py` or the login), and then try with `call.py`: marina buys 0 lamps; marina buys 2000000; marina adds a product with the `sku` in small letters; someone without a login sends a movement with `discount=5`.
2. Why does "at least 1" stay in `rules.py`, if "at most 1000000" is in `schemas.py`?
3. A seller writes `Ana Souza, 555-0100` in the `reference` of a reservation. Does a limit stop it? What would you do?

Compare with the [answer](../answers/README.md#limiting-what-comes-in). Delete `strange.py` and commit.

## Summary

Break it first, then give every input a size, a range, a set of characters and a list of known fields. Refuse early, and name what must be corrected.

## Navigation

[Guide](../../../README.md) · [Previous: Permission on Each Operation](../permission-on-each-operation/README.md) · [Next: Secrets of the Service](../secrets-of-the-service/README.md)
