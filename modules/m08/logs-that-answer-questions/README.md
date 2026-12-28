# Logs That Answer Questions

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Follow one request through the logs without recording personal data or secrets

## Prerequisites

[Proof on a Clean Machine](../../m07/a-clean-machine/README.md), with Stockhouse 0.6 in `my-stockhouse`, everything committed and all the tests passing. In each new terminal, set the address of the database and `STOCKHOUSE_ENVIRONMENT=practice`, as in M07.

## Concepts

Ana says: "a sale failed this morning". Today the log answers with lines like this one, where M05 found a token:

```text
INFO:     127.0.0.1:34064 - "GET /products?token=my-secret-token HTTP/1.1" 401 Unauthorized
```

It has no time, it does not say who called, and it repeats whatever came in the address. It says too little and too much at once.

The new log writes one line of JSON for each request, with four decisions:

- **A number for each request**, also sent to the client in the header `X-Request-ID`. It joins the complaint, the answer and the lines.
- **The service chooses the number.** One that comes from outside could repeat, or carry something into the log.
- **The route and not the address:** `/products/{sku}/balances`, without the values.
- **The `id` of the person and not the name.** Whoever may read the table `users` can find the person, so the log still needs protection.

The cost: a question about a value, such as "which product was it?", has no answer in the log.

## Examples

Copy the finished files. The new `Dockerfile` only turns off the log of uvicorn:

```bash
cp ../backend-capstone-study-guide/stockhouse/1.0/app/logs.py app/
cp ../backend-capstone-study-guide/stockhouse/1.0/app/errors.py app/
cp ../backend-capstone-study-guide/stockhouse/1.0/tests/test_logs.py tests/
cp ../backend-capstone-study-guide/stockhouse/1.0/tests/test_layers.py tests/
cp ../backend-capstone-study-guide/stockhouse/1.0/tests/test_limits.py tests/
cp ../backend-capstone-study-guide/stockhouse/1.0/Dockerfile .
```

In `app/logs.py`, find `# The pattern of the route`. Replace this comment and the four lines below it, up to `user=scope.get("user_id"))`, with the version that most people would write first:

```python
            record(logging.INFO, "request", method=scope["method"], route=scope["path"], status=status)
```

Now connect it in `app/main.py`. Add `import logging`, import `logs` beside `__version__` and `unexpected` beside `add_errors`. The four new lines are the ones with `logs.`:

```python
    settings = settings or load_settings()
    logs.configure()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.engine = build_engine(settings.database_url)
        logs.record(logging.INFO, "started", version=__version__, environment="practice" if settings.practice else "shop")
        yield
        app.state.engine.dispose()
        logs.record(logging.INFO, "stopped")

    app = FastAPI(title="Stockhouse", version=__version__, lifespan=lifespan)
    add_errors(app)
    app.add_middleware(BodyLimit)
    app.add_middleware(logs.RequestLog, defect=unexpected)  # the last one added is the first to receive a request
```

Run `python -m pytest -q tests/test_logs.py`. Four tests fail, and each one names something that the first version forgot: the values of the address, the person, the level of a failure and the noise of the health checks. Write the final version in the place of your line:

```python
            # The pattern of the route, such as /products/{sku}. An unknown address has none, and is not copied here.
            route = getattr(scope.get("route"), "path", None)
            if status >= 400 or route not in QUIET:
                record(logging.ERROR if status >= 500 else logging.INFO, "request", method=scope["method"], route=route,
                       status=status, ms=round((time.perf_counter() - start) * 1000), user=scope.get("user_id"))
```

One test still fails, because nobody tells the log who called. In `app/routes.py`, change `someone`:

```python
def someone(request: Request, database: Database, token: Token) -> access.Person:
    person = access.person_of(database, token)
    request.scope["user_id"] = person.id  # for the log, which keeps the number and never the name
    return person
```

In `call.py`, add the number to the two `return` lines of `send`, so that you see it after each answer:

```python
            return response.status, response.read().decode(), response.headers["X-Request-ID"]
        # and in the except
        return error.code, error.read().decode(), error.headers["X-Request-ID"]
```

## Expected results

The whole suite ends with `199 passed`, plus the tests of your own. Start the service without the log of uvicorn and send our lines to a file outside the repository. If the container `api` of M07 is running, stop it first with `docker compose stop api`:

```bash
python -m uvicorn app.main:create_app --factory --no-access-log > ../service.log
```

In the other terminal, Ana tries to sell too much:

```bash
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=500
```

```text
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"25 units of LAMP-E27 are available in NORTH.","available":25} 9e29f7adcbafe2ef
```

Search for your number, in Bash and in PowerShell:

```bash
grep 9e29f7adcbafe2ef ../service.log
```

```powershell
Select-String 9e29f7adcbafe2ef ../service.log
```

```json
{"time": "2026-12-28T08:17:59.436+00:00", "level": "info", "event": "request", "request": "9e29f7adcbafe2ef", "method": "POST", "route": "/movements", "status": 409, "ms": 22, "user": 2}
```

Run on Linux with PostgreSQL 17 in Docker. User 2 is Ana. A refusal has the level `info`, because the service worked. In a container, the same lines come from `docker compose logs --no-log-prefix api`.

## Common errors

"The answer has no number": the middleware is missing in `main.py`, or an old service is still running. Logging everything "just in case": the useful line disappears, and a secret enters one day. Writing 409 as an error: soon nobody looks at errors. Adding `RequestLog` before `BodyLimit`: the refusals of the limit would have no line.

## Safety

Passwords, tokens and the address of the database never go to a log. The [OWASP list](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) has more examples. Keep `service.log` out of Git and delete it when you finish.

## Guided activity

1. Someone asks for more fields in the line. For each one, decide yes or no, with the reason: the body of the request, the `reference` of a reservation, the `sku`, the username, the `type` of a refusal.
2. Using only the line above, write what you can tell Ana about the failed sale and what you cannot. Would the database know the rest? And for a sale that was accepted?
3. Accept the number of the client for a moment, with the line below in `app/logs.py`. Restart the service and send the two requests. What does a search for this number find now? Which test notices? Undo it:

```python
        number = dict(scope["headers"]).get(b"x-request-id", b"").decode() or secrets.token_hex(8)
```

```bash
curl -H "X-Request-ID: 9f2c41d07be35a18" http://127.0.0.1:8000/products
curl -H "X-Request-ID: 9f2c41d07be35a18" http://127.0.0.1:8000/no-such-address
```

4. Add this defect to the list in `tools/defects.json`, after a comma, and run `python tools/judge.py "the log"`. Then record the decision in `docs/decisions` and commit:

```json
{"name": "the log repeats the address with its values", "file": "app/logs.py", "old": "route = getattr(scope.get(\"route\"), \"path\", None)", "new": "route = scope[\"path\"]"}
```

In PowerShell, write `curl.exe`. Compare with the [answer](../answers/README.md#logs-that-answer-questions). For the idea in general, see [request IDs and logs](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m06/observability/README.md).

## Summary

One line for each request, with a number that the client also receives. Write what helps to find a failure, leave out the values, and let a test search for what must never appear.

## Navigation

[Guide](../../../README.md) · [Next: Diagnosing a Failure](../diagnosing-a-failure/README.md)
