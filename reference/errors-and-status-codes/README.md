# Errors and Status Codes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

The refusals of Stockhouse: when each one appears and what the client can do. The bodies are shortened.

## 401 Unauthorized

The service does not know who is calling: the token is missing, wrong or old, or the login failed. Log in again.

**Syntax**

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer
```

**Example**

```json
{"type": "/problems/not-authenticated", "status": 401, "detail": "Log in first, and send the token."}
```

**Caution:** Do not say whether the user or the password was wrong. The answer would tell a stranger which users exist.

**Learn:** [Adding Login to the Service](../../modules/m05/adding-login/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.2)

## 403 Forbidden

The service knows who is calling, and this person may not do it. A new login changes nothing.

**Syntax**

```python
raise NotAllowed("DETAIL")
```

**Example**

```json
{"type": "/problems/not-allowed", "status": 403, "detail": "Only a manager may do this."}
```

**Caution:** Without a token, answer 401 and not 403. Otherwise, the client does not learn that a login would help.

**Learn:** [Permission on Each Operation](../../modules/m05/permission-on-each-operation/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.4)

## 404 Not Found

A code or a number in the request does not exist: a product, a warehouse or a reservation.

**Syntax**

```python
raise NotFound("DETAIL")
```

**Example**

```json
{"type": "/problems/not-found", "status": 404, "detail": "There is no product LAMP-E99."}
```

**Caution:** An address that does not exist is also a 404, but its `type` is `about:blank`. Look at `type` before you blame the code of the product.

**Learn:** [Recording Movements](../../modules/m04/recording-movements/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.5)

## 409 Conflict

The request makes sense, but it does not fit the state of the stock now. The same request may work later.

**Syntax**

```python
raise NotEnoughUnits("DETAIL", available=NUMBER)
```

**Example**

```json
{"type": "/problems/reservation-closed", "status": 409,
 "detail": "The reservation was already delivered.", "state": "delivered"}
```

**Caution:** Return the value that helps the client to decide, such as `available` or `state`, and not only the word "conflict".

**Learn:** [Reservations](../../modules/m04/reservations/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.10)

## 413 Content Too Large

The body is larger than the limit of 16 KiB. It is refused by the header, before the service reads it.

**Syntax**

```python
if int(headers.get(b"content-length", b"0")) > LARGEST:
    refusal = problem("too-large", 413, "The body is too large", "DETAIL")
```

**Example**

```json
{"type": "/problems/too-large", "status": 413, "detail": "The limit is 16384 bytes."}
```

**Caution:** A body sent in pieces has no size to check. Stockhouse refuses it with 411, `length-required`.

**Learn:** [Limiting What Comes In](../../modules/m05/limiting-input/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.14)

## 422 Unprocessable Content

The request is wrong whatever the stock is: a missing field, a quantity of 0 or a wrong format. Correct it before you send it again.

**Syntax**

```json
{"type": "/problems/invalid-request", "status": 422, "errors": [{"field": "NAME", "message": "TEXT"}]}
```

**Example**

```json
{"type": "/problems/invalid-request", "status": 422,
 "errors": [{"field": "quantity", "message": "Input should be a valid integer"}]}
```

**Caution:** The original handler of FastAPI has another format and returns the value that was sent. Stockhouse replaces it, because that value could be a password.

**Learn:** [One Error Format](../../modules/m02/one-error-format/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.21)

## 500 Internal Server Error

The service has a defect. The client receives a number, and the log with that number says which error and where.

**Syntax**

```json
{"type": "/problems/internal", "status": 500, "request": "NUMBER"}
```

**Example**

```json
{"type": "/problems/internal", "title": "The service failed", "status": 500,
 "detail": "The failure was recorded. Trying again may not help.", "request": "0f4018862dfbf368"}
```

**Caution:** Never put the text of the exception in the answer. It can show SQL, a path or the data of someone.

**Learn:** [Diagnosing a Failure](../../modules/m08/diagnosing-a-failure/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.6.1)

## 503 Service Unavailable

The database does not answer, or gave up on this request. Wait, and send the same request with the same key.

**Syntax**

```python
except (OperationalError, InterfaceError) as error:
    raise Unavailable from error
```

**Example**

```json
{"type": "/problems/unavailable", "title": "The service cannot work now", "status": 503,
 "detail": "Nothing was changed. Try again later."}
```

**Caution:** If the connection drops during the commit, nobody knows whether the change was saved. Only a repetition with the same `Idempotency-Key` is safe.

**Learn:** [Safe Retries](../../modules/m04/safe-retries/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.6.4)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: API Conventions](../api-conventions/README.md) · [Next: Database Patterns](../database-patterns/README.md)
