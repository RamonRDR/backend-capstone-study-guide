# Secrets of the Service

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Keep the secrets of the service out of the code, the logs and the errors

## Prerequisites

[Limiting What Comes In](../limiting-input/README.md), with one test failing: the one about a defect of the service. For more about the subject, see [secrets and hardening](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/secrets-and-hardening/README.md).

## Concepts

Stockhouse has three secrets: the address of the database, which carries a password; the passwords of the people; and the tokens. You did not write any of them in the code. They leak in other ways: a line that someone added to understand a problem, an error that shows too much, a command that the terminal remembers.

So the question is not "where do I keep it?", but "where could it appear?":

| Place | What stops it in Stockhouse |
|---|---|
| The settings, when printed | `repr=False` in `app/settings.py` |
| The database, when copied | Only hashes of passwords and tokens |
| The address of a request, which the server writes in its log | The token goes in the header |
| An answer with an error | One format, without the value that was sent |
| The log of the service | No line writes a body, and a test searches for the secrets |
| The history of the terminal | `app/users.py` asks for the password, and never takes it as an argument |
| Git | Read `git status` and search before each commit |

An unexpected error has two readers. The person who repairs the service needs the details, so they go to the log. The client can do nothing with them, so it receives only that the service failed.

## Examples

In `app/errors.py`, add the function, and register it at the end of `add_errors`:

```python
def unexpected(request: Request, error: Exception) -> JSONResponse:
    """A defect of the service. The server writes the details in its log, and the client receives none of them."""
    return problem("internal", 500, "The service failed", "The failure was recorded. Trying again may not help.")


# At the end of add_errors:
    app.add_exception_handler(Exception, unexpected)
```

Now the test that searches for the secrets. In `tests/test_access.py`, add the imports at the top and the two tests at the end:

```python
import logging

from sqlalchemy import select

from app.models import Token, User


def test_no_secret_is_kept_or_logged(session, shop, caplog):
    caplog.set_level(logging.DEBUG)
    token = log_in(shop).json()["token"]
    log_in(shop, password="a-wrong-secret")
    kept = str(session.execute(select(User.password)).all()) + str(session.execute(select(Token.hash)).all())
    for secret in (token, "practice-only", "a-wrong-secret"):
        assert secret not in kept and secret not in caplog.text


def test_a_wrong_body_does_not_come_back(shop):
    response = shop.post("/login", json={"username": "ana", "password": "practice-only", "pin": "4711"})
    assert response.status_code == 422 and response.json()["errors"][0]["field"] == "pin"
    assert "4711" not in response.text and "practice-only" not in response.text
```

Run the tests, restart the service and look at some of the places. In PowerShell, write `curl.exe`:

```bash
python -m pytest -q
python -c "from app.settings import load_settings; from app.database import build_engine; s = load_settings(); print(s); print(build_engine(s.database_url).url)"
curl "http://127.0.0.1:8000/products?token=my-secret-token"
git grep -n practice-only
git log --oneline -S practice-only
```

## Expected results

The tests end with `140 passed`. The settings and the address hide the password. This was run on Linux with PostgreSQL 17 in Docker:

```text
Settings()
postgresql+psycopg://stockhouse:***@127.0.0.1:5433/stockhouse
```

The request with the token in the address receives 401. But look at the terminal of the service. The token is there, and logs are copied, sent and kept for months:

```text
INFO:     127.0.0.1:41746 - "GET /products?token=my-secret-token HTTP/1.1" 401 Unauthorized
```

`git grep` finds the public password in `compose.yaml`, `call.py`, `app/seed.py` and the tests, and `git log -S` finds the commits that brought or removed it. Here this is expected. With a real password, each line would be a problem.

## Common errors

Deleting a secret in a new commit: the old commit still has it. Change the secret first, and then clean. Hiding the error from the log too: the client is safe, and nobody can repair the service. Writing only "Internal Server Error" as text: a client that reads JSON breaks at the worst moment.

## Safety

The command that sets `STOCKHOUSE_DATABASE_URL` stays in the history of your terminal. With the public password this is harmless. With a real one, load it from a file outside the repository that only you can read, or from the place where your team keeps secrets.

## Guided activity

Commit. Then plant each leak alone, predict whether a test finds it, run the tests and undo it:

1. In `login` of `app/routes.py`, before the `return`: `__import__("logging").getLogger("stockhouse").info("login: %s", body)`.
2. In `invalid` of `app/errors.py`, `"value": one["input"]` beside `"message"`.
3. In the same place as item 1: `print("login:", body)`.

One of them passes all the tests. Write the test that finds it, in a new file, `tests/test_secrets.py`. The last leak is real, and nobody planted it. Run the command below, type any password with 12 characters or more, and read the end of the error. What appears there, and which argument of `create_engine` hides it?

```bash
python -m app.users add aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa seller
```

Compare with the [answer](../answers/README.md#secrets-of-the-service).

## Summary

Ask where a secret could appear, and search there with a test. The log receives the details, the client receives one short refusal, and neither receives a password.

## Navigation

[Guide](../../../README.md) · [Previous: Limiting What Comes In](../limiting-input/README.md) · [Next: Recording Who Did It](../who-did-it/README.md)
