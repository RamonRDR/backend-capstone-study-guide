# Contract of version 1.0

This is the plan. `GET /openapi.json` says what the running version already offers.

## Resources and operations

| Operation | Success | Refusals | Since |
|---|---|---|---|
| `GET /health` | 200 | | 0.1 |
| `GET /ready` | 200 | 503 | 0.1 |
| `GET /products` | 200 | | 0.3 |
| `GET /products/{sku}/balances` | 200 | 404 | 0.3 |
| `GET /products/{sku}/movements` | 200 | 404 | 0.3 |
| `POST /movements` | 201 | 404, 409, 422 | 0.3 |
| `POST /transfers` | 201 | 404, 409, 422 | 0.3 |
| `POST /reservations` | 201 | 404, 409, 422 | 0.3 |
| `POST /reservations/{id}/release` | 200 | 404, 409 | 0.3 |
| `POST /reservations/{id}/deliver` | 200 | 404, 409 | 0.3 |

From 0.4 on, every operation except `/health` and `/ready` can also answer 401 and 403.

## Errors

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
| `/problems/not-found` | 404 | Check the code |
| `/problems/not-enough-units` | 409 | Offer the quantity in `available` |
| `/problems/reservation-closed` | 409 | Read the reservation again |

## Compatibility

A new optional field, a new operation and a new field in an answer are compatible, and clients must ignore what they do not know. Removing or renaming anything, a new required field, and a new meaning for a status are not. Before 1.0, such a change needs a line in the changelog. After 1.0, it needs a new address, `/v2`, beside the old one.

## Open questions

- Which reason do the two movements of a transfer have? Before the transfer slice, in 0.3.
- How does a client say "this is the same request again"? Before the first `POST` is used, in 0.3.
