# Recording Who Did It

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Record who changed the stock in the same transaction as the change

## Prerequisites

[Secrets of the Service](../secrets-of-the-service/README.md), with the planted leaks undone and all tests passing.

## Concepts

The service refuses a correction from a seller, but the second half of the request of Marina is still open: "I want to know who did it". The history has the change and the moment, and no name.

Four decisions:

- **The author is a column of the movement**, `user_id`, written by the same `INSERT`. It is in the transaction of the change, so there is no change without an author and no author of a change that did not happen. A log line would be outside the transaction and could disagree.
- **The person comes from the token**, never from the body. What the client writes about itself is not evidence.
- **Old rows stay empty.** Nobody recorded who did them. A user called "unknown" would look like a fact, and `NULL` says what is true.
- **Only a manager sees the names**, in the field `by`, because Marina said that a seller does not need them.

A reservation needs two names, `created_by` and `closed_by`, because one person may set it aside and another may deliver it.

## Examples

The columns came with migration 0004. Bring the complete tests of access, and see three fail with `python -m pytest -q tests/test_access.py`:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_access.py tests/test_access.py
```

In `app/stock.py`, `change_balance` receives the person and writes the author. Every movement passes here, so one place is enough:

```python
def change_balance(session: Session, person: Person, sku: str, code: str, change: int, reason: str) -> tuple[int, int]:

    # and at the end of the same function
    movement = session.scalar(insert(Movement).values(
        product_id=product, warehouse_id=warehouse, change=change, reason=reason, user_id=person.id).returning(Movement.id))
```

In `record_movement`, pass the person on. The key also belongs to who sent it, so another person who repeats it does not receive the saved answer:

```python
        movement, balance = change_balance(session, person, sku, warehouse, change, reason)

        return once(session, key, {"by": person.id, "movement": [sku, warehouse, reason, quantity]}, work)
```

In `app/catalog.py`, import `User` from `app.models` and `MANAGER` from `app.rules`. The function `list_movements` receives `role: str` after `engine`, and begins like this:

```python
    columns = [Movement.id, Warehouse.code.label("warehouse"), Movement.change, Movement.reason, Movement.created_at]
    if role == MANAGER:
        columns.append(User.username.label("by"))
    with transaction(engine) as session:
        query = (select(*columns).join(Warehouse, Warehouse.id == Movement.warehouse_id)
                 .outerjoin(User, User.id == Movement.user_id)
                 .where(Movement.product_id == product_id(session, sku)))
```

The `outerjoin` keeps the movements without an author. The rest repeats the same step in transfers, reservations and routes. Commit, copy the three files, and read what `git diff` shows before you accept it:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/app/stock.py app/stock.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/catalog.py app/catalog.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/routes.py app/routes.py
git diff app
python -m pytest -q
```

Restart the service. Ana sells, Marina corrects, and Ana tries to sell too much:

```bash
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=2
python call.py marina POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-1
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=500
python call.py marina GET "/products/LAMP-E27/movements?limit=3"
python call.py ana GET "/products/LAMP-E27/movements?limit=1"
```

## Expected results

The suite ends with `151 passed`, counting your `tests/test_secrets.py`. The last three answers, on Linux with PostgreSQL 17 in Docker:

```text
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"19 units of LAMP-E27 are available in NORTH.","available":19}
200 {"items":[{"id":16,"warehouse":"NORTH","change":-1,"reason":"correction","created_at":"2026-12-28T02:21:26.152454Z","by":"marina"},{"id":15,"warehouse":"NORTH","change":-2,"reason":"sale","created_at":"2026-12-28T02:21:25.872797Z","by":"ana"},{"id":14,"warehouse":"NORTH","change":-1,"reason":"sale","created_at":"2026-12-28T02:21:22.043211Z","by":null}],"next":14}
200 {"items":[{"id":16,"warehouse":"NORTH","change":-1,"reason":"correction","created_at":"2026-12-28T02:21:26.152454Z"}],"next":16}
```

The refused sale left no line and no author. Marina sees names, and `null` in the movement from before this lesson. Ana sees the same correction without the field `by`. The field is absent: a `null` there would say "before the login", which is false.

## Common errors

Making `user_id` required in the migration: PostgreSQL refuses, because the old rows have no value, and the easy way out is to invent one. Using `join` in place of `outerjoin`: the old movements disappear from the list of the manager. Copying the username into the movement: if the name changes, the history has two names for one person.

## Safety

This record says which account acted, not which hand was on the keyboard. A shared password makes it worthless, so each person needs their own. It also does not cover someone who writes SQL directly in the database. And going down from migration 0004 deletes all the authors.

## Guided activity

1. Ana leaves the shop. Predict what each command does, run them, and then read the history as marina. What does `by` show in the sale of Ana?

```bash
python tools/sql.py "DELETE FROM tokens; DELETE FROM users WHERE username = 'ana'"
python -m app.users disable ana
```

2. List the corrections with their authors, using the query below. You know that marina made two of the empty ones, in [Permission on Each Operation](../permission-on-each-operation/README.md). May you fill in the name now?

```bash
python tools/sql.py "SELECT m.id, m.change, u.username FROM movements AS m LEFT JOIN users AS u ON u.id = m.user_id WHERE m.reason = 'correction' ORDER BY m.id"
```

3. Someone proposes a table `audit`, written by a second transaction right after the change, "so that `stock.py` stays clean". Describe two ways in which the table and the movements disagree.

Compare with the [answer](../answers/README.md#recording-who-did-it), and bring Ana back for the next lesson:

```bash
python tools/sql.py "UPDATE users SET active = true WHERE username = 'ana'"
```

## Summary

The author enters with the change, in one transaction, and comes from the token. What was not recorded stays empty, and only who needs the names sees them.

## Navigation

[Guide](../../../README.md) · [Previous: Secrets of the Service](../secrets-of-the-service/README.md) · [Next: Basic Security Review](../basic-security-review/README.md)
