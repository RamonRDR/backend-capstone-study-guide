# API Conventions

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

What every client of Stockhouse can expect from the API. Tokens and long answers are shortened.

## GET /health

Says that the process is alive, and which version it is. It never asks the database.

**Syntax**

```http
GET /health
```

**Example**

```http
HTTP/1.1 200 OK

{"status":"ok","version":"1.0.0"}
```

**Caution:** A 200 here does not mean that a sale can be recorded. With the database stopped, the answer is still 200.

**Learn:** [Running the First Milestone](../../modules/m00/running-the-first-milestone/README.md) · [Documentation](https://fastapi.tiangolo.com/tutorial/first-steps/)

## GET /ready

Says whether the service can work now: the database answers and has the tables and columns of this version.

**Syntax**

```http
GET /ready
```

**Example**

```http
HTTP/1.1 503 Service Unavailable

{"status":"database not migrated"}
```

**Caution:** Do not restart the process because of a 503 here. When the database returns, `/ready` answers 200 by itself.

**Learn:** [The First Migration](../../modules/m03/first-migration/README.md) · [Documentation](https://fastapi.tiangolo.com/advanced/response-change-status-code/)

## Authorization: Bearer

Carries the token of `POST /login` in each request. In Stockhouse, it is valid for one hour.

**Syntax**

```http
Authorization: Bearer TOKEN
```

**Example**

```http
GET /products
Authorization: Bearer RtuoGsQ5...

HTTP/1.1 200 OK
```

**Caution:** Never send the token in the address. Addresses are kept in histories and logs.

**Learn:** [Adding Login to the Service](../../modules/m05/adding-login/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc6750.html#section-2.1)

## Idempotency-Key

Names a request that the client may send again. The stock changes once, and each repetition receives the first answer.

**Syntax**

```http
Idempotency-Key: VALUE CHOSEN BY THE CLIENT
```

**Example**

```http
POST /movements
Idempotency-Key: till-1-0042

HTTP/1.1 201 Created

{"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
```

**Caution:** A new sale needs a new key. The same key with another body receives 422, `key-reused`. The header is still a draft of the IETF, so each API defines its own details.

**Learn:** [Safe Retries](../../modules/m04/safe-retries/README.md) · [Documentation](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/)

## X-Request-ID

Gives a number to each answer, also to a refusal. The same number is in the log.

**Syntax**

```http
X-Request-ID: 16 HEXADECIMAL CHARACTERS
```

**Example**

```http
HTTP/1.1 409 Conflict
X-Request-ID: 1a730b84d364f35f
```

**Caution:** The service always creates the number and ignores one that the client sends, which could repeat or confuse the log.

**Learn:** [Logs That Answer Questions](../../modules/m08/logs-that-answer-questions/README.md) · [Documentation](https://fastapi.tiangolo.com/tutorial/middleware/)

## after and next

Read a long list in pages. Send the value of `next` as `after`, and stop when `next` is `null`.

**Syntax**

```http
GET /products?limit=NUMBER&after=NEXT
```

**Example**

```http
GET /products/LAMP-E27/movements?limit=2

{"items":[{"id":9, ...}, {"id":8, ...}],"next":8}

GET /products/LAMP-E27/movements?limit=2&after=8
```

**Caution:** `next` is a position, not a page number. `limit` goes from 1 to 100, and is 50 when it is missing.

**Learn:** [Lists and Reports](../../modules/m04/lists-and-reports/README.md) · [Documentation](https://fastapi.tiangolo.com/tutorial/query-params/)

## 201 Created

Says that a `POST` created something: a product, a movement, a transfer or a reservation. The body brings the result.

**Syntax**

```python
@private.post("/RESOURCE", status_code=201, response_model=schemas.MODEL)
```

**Example**

```http
POST /products

HTTP/1.1 201 Created

{"sku":"PLUG-3","name":"Plug"}
```

**Caution:** FastAPI answers 200 when you forget `status_code`. Release and deliver answer 200 on purpose, because they change a reservation that already exists.

**Learn:** [The First Complete Slice](../../modules/m04/first-complete-slice/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.2)

## application/problem+json

Gives the same format to every refusal. The client decides by `type` and may read extra fields.

**Syntax**

```json
{"type": "/problems/NAME", "title": "TEXT", "status": 409, "detail": "TEXT"}
```

**Example**

```json
{"type": "/problems/not-enough-units", "title": "Not enough units", "status": 409,
 "detail": "15 units of LAMP-E27 are available in NORTH.", "available": 15}
```

**Caution:** The texts of `title` and `detail` are for people and may change. A client that compares them will break.

**Learn:** [One Error Format](../../modules/m02/one-error-format/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9457.html#section-3)

## GET /openapi.json

Describes the operations, the fields and the statuses that the running version offers. The page `/docs` is made from it.

**Syntax**

```http
GET /openapi.json
```

**Example**

```json
{"paths": {"/transfers": {"post": {"responses": {"201": {}, "401": {}, "404": {}, "409": {}, "422": {}, "503": {}}}}}}
```

**Caution:** The example shows only the statuses of one operation. FastAPI does not see a refusal that your rules create, so declare it in `responses`.

**Learn:** [Testing the Contract](../../modules/m06/testing-the-contract/README.md) · [Documentation](https://fastapi.tiangolo.com/tutorial/first-steps/)

## Compatible change

Adds something without breaking a client that already works. From 1.0 on, a breaking change goes to a new address, `/v2`.

**Syntax**

```text
Compatible: a new operation, a new optional field, a new field in an answer
Breaking:   something removed or renamed, a new required field, a lower limit
```

**Example**

```text
Compatible: "note" is added to the answer of POST /movements
Breaking:   POST /transfers: the field driver is now required
```

**Caution:** The new meaning of an old field also breaks clients, and no tool notices it.

**Learn:** [Contract and Compatibility](../../modules/m02/contract-and-compatibility/README.md) · [Documentation](https://semver.org/)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Design and Decisions](../design-and-decisions/README.md) · [Next: Errors and Status Codes](../errors-and-status-codes/README.md)
