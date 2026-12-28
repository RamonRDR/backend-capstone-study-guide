# Contract of version 1.0

This is the plan. `GET /openapi.json` says what the running version already offers.

## Resources and operations

| Operation | Success | Refusals | Since |
|---|---|---|---|
| `GET /health` | 200 | | 0.1 |
| `GET /ready` | 200 | 503 | 0.1 |
| `POST /login` | 200 | 401, 422 | 0.4 |
| `POST /logout` | 204 | 401 | 0.4 |
| `POST /products` | 201 | 403, 409, 422 | 0.3 |
| `POST /warehouses` | 201 | 403, 409, 422 | 0.3 |
| `GET /products` | 200 | 422 | 0.3 |
| `GET /products/{sku}/balances` | 200 | 404, 422 | 0.3 |
| `GET /products/{sku}/movements` | 200 | 404, 422 | 0.3 |
| `POST /movements` | 201 | 403, 404, 409, 422 | 0.3 |
| `POST /transfers` | 201 | 404, 409, 422 | 0.3 |
| `POST /reservations` | 201 | 404, 409, 422 | 0.3 |
| `GET /reservations/{id}` | 200 | 404, 422 | 0.3 |
| `POST /reservations/{id}/release` | 200 | 404, 409, 422 | 0.3 |
| `POST /reservations/{id}/deliver` | 200 | 404, 409, 422 | 0.3 |

Every operation except `/health` can also answer 503 when the database is away. Every operation except `/health`, `/ready` and `/login` answers 401 without a valid token. [roles.md](roles.md) says who may do what.

Three operations entered after the first plan. R1 asks to record products and warehouses, and no operation did it. The advice "read the reservation again" had no address to read.

## Login

`POST /login` receives `username` and `password`, and answers `token`, `expires_in` (in seconds) and `role`. Send the token in the header `Authorization: Bearer ...`, never in the address, because addresses are kept in logs. After one hour, log in again. `POST /logout` ends the token before that. The key of a repeated request belongs to the person who sent it.

A manager also receives `by` in each movement, with the username. It is `null` for a movement from before 0.4.

## Bodies

| Operation | Fields |
|---|---|
| `POST /products` | `sku`, `name` |
| `POST /warehouses` | `code`, `name` |
| `POST /movements` | `sku`, `warehouse`, `reason` (`purchase`, `sale` or `correction`), `quantity` |
| `POST /transfers` | `sku`, `origin`, `destination`, `quantity` |
| `POST /reservations` | `sku`, `warehouse`, `quantity`, `reference` (the number of an order, never the name of a person) |

The `quantity` is at least 1, because the reason already gives the direction. Only a correction may be negative, when units are missing. One request moves up to 1000000 units.

An unknown field is refused, and a number between quotes is not a number. A body has up to 16 KiB and must come with its size.

## Repeated requests

`POST /movements`, `POST /transfers` and `POST /reservations` accept the header `Idempotency-Key`, with up to 80 characters. A client that may send the same request again chooses a new key for each new request and repeats it only with the same one. The stock changes once, and each repetition receives the first answer. A refused request does not use its key. Without the header, each request counts. Release and deliver need no key: the second one receives 409, with the `state` in which the reservation is.

## Lists

`GET /products` and `GET /products/{sku}/movements` answer `items` and `next`. Send the value of `next` as `after` to receive the next page. When `next` is `null`, the list ended. `limit` goes from 1 to 100, and is 50 when it is missing. Products come in the order of their codes, and movements come with the newest first.

## Errors

Every answer, also a refusal, has the header `X-Request-ID`, with a number of its own. Send this number when you report a problem.

Every refusal has the same format, with the media type `application/problem+json`:

```json
{
  "type": "/problems/not-enough-units",
  "title": "Not enough units",
  "status": 409,
  "detail": "25 units of LAMP-E27 are available in NORTH.",
  "available": 25
}
```

A client decides by `type` and reads extra fields such as `available`. The texts of `title` and `detail` may change at any time.

| `type` | Status | What the client can do |
|---|---:|---|
| `/problems/invalid-request` | 422 | Correct the fields listed in `errors` |
| `/problems/key-reused` | 422 | Choose a new key for a new request |
| `/problems/not-authenticated` | 401 | Log in, and send the token |
| `/problems/not-allowed` | 403 | Ask a manager |
| `/problems/not-found` | 404 | Check the code |
| `/problems/already-exists` | 409 | Use the one that exists, or choose another code |
| `/problems/not-enough-units` | 409 | Offer the quantity in `available` |
| `/problems/reservation-closed` | 409 | Look at `state`: it was already released or delivered |
| `/problems/length-required` | 411 | Send the header `Content-Length` |
| `/problems/too-large` | 413 | Send less |
| `/problems/internal` | 500 | Tell the team, with the number in `request`: it is a defect |
| `/problems/unavailable` | 503 | Wait, and send the same request with the same key |

An address or a method that does not exist has the type `about:blank`, because the status already says everything.

## Compatibility

0.4 breaks the contract of 0.3: the login is required, and unknown fields are refused. It is allowed because nothing before 1.0 is in use.

A new optional field, a new operation and a new field in an answer are compatible, and clients must ignore what they do not know. Removing or renaming anything, a new required field, and a new meaning for a status are not. Before 1.0, such a change needs a line in the changelog. From 1.0 on, it needs a new address, `/v2`, beside the old one.
