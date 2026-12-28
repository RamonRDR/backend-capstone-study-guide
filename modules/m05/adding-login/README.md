# Adding Login to the Service

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Add login with hashed passwords and short-lived tokens without changing the business rules

## Prerequisites

[Who May Do What](../who-may-do-what/README.md), with `docs/roles.md` and `call.py` in `my-stockhouse`, and everything committed. To review how tokens work, see [tokens](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/tokens/README.md).

## Concepts

The service already works, and the 108 tests of milestone 0.3 say so. The login must arrive beside the rules of the stock, not inside them. There is a simple proof: `app/stock.py` and `app/catalog.py` do not change in this lesson, and the old tests still pass.

Two choices need a reason that belongs to this project:

- **The password** is kept with scrypt, which comes with Python. Argon2id is the first choice of the [OWASP guide](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), but it would be one more dependency to update. The same guide accepts scrypt with 16 MiB, 8 and 5.
- **The token** is a random value, valid for one hour, and the table keeps only its hash. A signed token would save one query per request, but it stays valid until it expires and needs a signing key to protect. A person who leaves the shop must lose the access on the same day, and there is only one service.

The refusal is also a decision. "This user does not exist" would help someone to collect names. So a wrong user and a wrong password receive the same answer, after the same work.

## Examples

Copy the finished parts. The migration and the models also bring the columns for who did each change, which wait empty until [Recording Who Did It](../who-did-it/README.md):

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/migrations/versions/0004_users_and_authors.py migrations/versions/0004_users_and_authors.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/models.py app/models.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/access.py app/access.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/users.py app/users.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/seed.py app/seed.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/conftest.py tests/conftest.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_database.py tests/test_database.py
```

Read `app/access.py`. This is the function that the lesson is about:

```python
def login(engine: Engine, username: str, password: str) -> dict:
    """Give a token, or one refusal that does not say which part was wrong."""
    with transaction(engine) as session:
        user = session.execute(select(User.id, User.password, User.role).where(User.username == username, User.active)).one_or_none()
    # Outside the transaction, because this is slow on purpose and must not hold a connection.
    saved = user.password if user else NOBODY
    correct = hmac.compare_digest(hash_password(password, saved.partition("$")[0]), saved)
    if user is None or not correct:
        raise NotAuthenticated("The user or the password is wrong.")
    with transaction(engine) as session:
        session.execute(delete(Token).where(Token.expires_at < func.now()))
        token = new_token(session, user.id)
    return {"token": token, "expires_in": int(LIFE.total_seconds()), "role": user.role}
```

Now connect it. In `app/rules.py`, add the roles and two refusals, beside the similar lines:

```python
SELLER, MANAGER = "seller", "manager"


class NotAuthenticated(Refusal):
    pass


class NotAllowed(Refusal):
    pass
```

In `app/errors.py`, add two lines to `PROBLEMS`, and change `refused`. A 401 must say how to authenticate:

```python
# In PROBLEMS:
    rules.NotAuthenticated: ("not-authenticated", 401, "Log in first"),
    rules.NotAllowed: ("not-allowed", 403, "Not allowed"),


def refused(request: Request, error: rules.Refusal) -> JSONResponse:
    response = problem(*PROBLEMS[type(error)], error.detail, **error.extra)
    if response.status_code == 401:
        response.headers["WWW-Authenticate"] = "Bearer"
    return response
```

Add these two classes to `app/schemas.py`:

```python
class Login(BaseModel):
    username: str
    password: str


class LoggedIn(BaseModel):
    token: str
    expires_in: Annotated[int, Field(description="In seconds.")]
    role: Literal["seller", "manager"]
```

In `app/routes.py`, import `access` from `app` and `HTTPBearer` from `fastapi.security`. Then add two lines to `DESCRIPTIONS`, and the rest after `router = APIRouter()`:

```python
# In DESCRIPTIONS:
    401: "The token is missing, wrong or old",
    403: "This person may not do it",


# After router = APIRouter():
bearer = HTTPBearer(auto_error=False, description="The token of POST /login.")


def token_of(sent: Annotated[Any, Depends(bearer)]) -> str | None:
    return sent.credentials if sent else None


Token = Annotated[str | None, Depends(token_of)]


def someone(database: Database, token: Token) -> access.Person:
    return access.person_of(database, token)


@router.post("/login", response_model=schemas.LoggedIn, responses=refusals(401, 422))
def login(body: schemas.Login, database: Database) -> dict:
    return access.login(database, **body.model_dump())


@router.post("/logout", status_code=204, responses=refusals(401), dependencies=[Depends(someone)])
def logout(database: Database, token: Token) -> None:
    access.logout(database, token)
```

In `FORBIDDEN` of `tests/test_layers.py`, add `"access.py": WEB,` and `"users.py": WEB,`. Then create `tests/test_access.py`:

```python
def log_in(client, username="ana", password="practice-only"):
    return client.post("/login", json={"username": username, "password": password})


def test_a_wrong_user_and_a_wrong_password_look_the_same(shop):
    wrong = [log_in(shop, password="practice"), log_in(shop, username="nobody")]
    assert [one.status_code for one in wrong] == [401, 401]
    assert wrong[0].json() == wrong[1].json()


def test_a_token_works_until_the_logout(shop):
    headers = {"Authorization": "Bearer " + log_in(shop).json()["token"]}
    assert shop.post("/logout", headers=headers).status_code == 204
    assert shop.post("/logout", headers=headers).status_code == 401
```

Migrate, load the sample people and run the tests. Then restart the service and log in:

```bash
python -m alembic upgrade head
python -m app.seed
python -m pytest -q
git diff --stat -- app/stock.py app/catalog.py
python call.py nobody POST /login username=ana password=practice-only
python call.py nobody POST /login username=ana password=wrong
python call.py nobody POST /login username=nobody password=wrong
python tools/sql.py "SELECT username, role, left(password, 30) AS password FROM users"
```

## Expected results

The tests end with `112 passed`, or a few more if you kept tests of your own in M04, and `git diff` prints nothing: the rules did not move. Run on Linux with PostgreSQL 17 in Docker:

```text
200 {"token":"Ux2kYvfGkcqKZT4xObJjku38fCFmVR7_BhPql_Mv-L8","expires_in":3600,"role":"seller"}
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"The user or the password is wrong."}
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"The user or the password is wrong."}
username  role     password
marina    manager  stockhouse-sample$2898b7843599
ana       seller   stockhouse-sample$2898b7843599
(2 rows)
```

The two sample people show the same salt because `app/seed.py` holds one fixed hash. A real person receives a new salt. The other operations are still open: the next lesson closes them.

## Common errors

"database not migrated" at `/ready`: the new models need migration 0004. The right password of `ana` is refused: run `python -m app.seed` again, because the people are new in that file. Logging in once for each test: each check is slow on purpose, so `conftest.py` creates the token directly.

## Safety

The password `practice-only` is public, so `marina` and `ana` exist only for practice. A password in a command line stays in the history of the terminal. Do it only with this one. For a real person, `python -m app.users add bruno seller` asks for the password without showing it.

## Guided activity

The two refusals have the same text. Do they take the same time? Save this as `timing.py`:

```python
"""How long does the login take to refuse? The best of five, in milliseconds."""
import time

from call import send


def best(username):
    times = []
    for _ in range(5):
        start = time.perf_counter()
        send("POST", "/login", {"username": username, "password": "wrong"})
        times.append(time.perf_counter() - start)
    return round(min(times) * 1000)


print("ana:", best("ana"), "ms, nobody:", best("nobody"), "ms")
```

1. Run it and write down the two numbers.
2. A colleague finds the line with `NOBODY` strange and simplifies: right after the first query, `if user is None:` raises the same refusal. Predict the new numbers and the result of the tests. Make the change, restart, measure, and undo it.
3. Write `docs/decisions/0006-passwords-with-scrypt-and-tokens-in-the-database.md` in your own words, and add it to the list. Include one situation that would make you choose signed tokens.

Compare with the [answer](../answers/README.md#adding-login-to-the-service). Delete `timing.py` and commit.

## Summary

Login arrived beside the rules, and the old tests prove it. A wrong user and a wrong password look the same in the text and in the time.

## Navigation

[Guide](../../../README.md) · [Previous: Who May Do What](../who-may-do-what/README.md) · [Next: Permission on Each Operation](../permission-on-each-operation/README.md)
