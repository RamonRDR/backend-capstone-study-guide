# Who May Do What

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Build a table of roles and operations and find the cases that nobody decided

## Prerequisites

[Lists and Reports](../../m04/lists-and-reports/README.md), with Stockhouse 0.3 running in `my-stockhouse`, the sample data loaded and the environment active in a second terminal.

## Concepts

Marina wrote: "Only some people should be able to correct the numbers, and I want to know who did it". Your service has no answer for this. It does not know who is calling, so everybody may do everything.

The temptation is to add a login now and decide the rest route by route. Then each route gets the opinion of the person who wrote it that day. A table comes first: one row for each operation, one column for each kind of person, and a yes or no in every cell.

Add one more column, "Decided by". It holds the name of who decided, or the word "nobody". This column does the real work, because it separates a decision of the client from your guess.

Keep the kinds of person few, because each new role brings more questions and more tests. Lumen has two: `seller` and `manager`.

## Examples

This module sends many requests, as different people. Create a small tool, `call.py`, in the root of `my-stockhouse`. It avoids JSON in the command line, which each terminal treats in its own way. It takes the place of `tools/call.py` from M04, which does not know people:

```python
"""Send one request to your own service, as nobody or as one of the sample people.

    python call.py nobody GET /products
    python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=1
"""
import json
import sys
import urllib.error
import urllib.request


def send(method, path, body=None, token=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request("http://127.0.0.1:8000" + path, data, method=method)
    request.add_header("Content-Type", "application/json")
    if token:
        request.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()


def log_in(username):
    return json.loads(send("POST", "/login", {"username": username, "password": "practice-only"})[1])["token"]


if __name__ == "__main__":
    who, method, path, *fields = sys.argv[1:]
    pairs = (field.split("=", 1) for field in fields)
    body = {name: int(value) if value.lstrip("-").isdigit() else value for name, value in pairs}
    print(*send(method, path, body or None, None if who == "nobody" else log_in(who)))
```

The login does not exist yet, so for now only `nobody` works. Correct the lamps without saying who you are, read the history and put the number back. Then ask the contract for the list of operations, so that your table forgets none:

```bash
python call.py nobody POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-5
python call.py nobody GET "/products/LAMP-E27/movements?limit=1"
python call.py nobody POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=5
python -c "from app.main import create_app; [print(method.upper(), path) for path, methods in create_app().openapi()['paths'].items() for method in methods]"
```

## Expected results

Run on Linux with PostgreSQL 17 in Docker, starting from the sample data. Your numbers change with what you recorded in M04. The answers of the first two commands:

```text
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-5,"reason":"correction","balance":20}
200 {"items":[{"id":8,"warehouse":"NORTH","change":-5,"reason":"correction","created_at":"2026-12-28T02:21:10.580318Z"}],"next":8}
```

Five lamps disappeared, and the history says when but not who. The last command prints 13 operations, from `POST /products` to `GET /ready`. They are the rows of your table.

## Common errors

Writing the table from memory: the operation that you forget is the one that stays open. Hiding a button on the screen and calling it a permission: anyone can send the request without the screen. Filling a doubtful cell with "yes, for now": nobody comes back to it.

## Safety

When you do not know, write "no" and ask. A person who is refused by mistake complains on the same day. A person who can do too much by mistake says nothing. Until the end of this module, keep the service on your own machine.

## Guided activity

Create `docs/roles.md` with this table:

| Operation | Not logged in | `seller` | `manager` | Decided by |
|---|---|---|---|---|
| Record a correction | No | No | Yes | Marina: "only managers" |

1. Add the other operations, and the login and the logout, which arrive in the next lesson. One operation of the contract needs more than one row. Which one, and why?
2. Fill the last column using only `request.md`, `docs/requirements.md` and `docs/acceptance.md`. Write "nobody" where you find no answer.
3. For each "nobody" that belongs to the business, write one question for Marina that shows a concrete case. Decide the technical ones yourself.

Compare with the [answer](../answers/README.md#who-may-do-what), which has the replies of Marina. The next lessons follow them.

## Summary

One row for each operation, few roles, and the name of who decided each cell. The cells marked "nobody" are the result that you were looking for.

## Navigation

[Guide](../../../README.md) · [Next: Adding Login to the Service](../adding-login/README.md)
