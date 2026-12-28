# Business Rules in One Place

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Keep the rules out of routes and queries so that each can be tested alone

## Prerequisites

[The First Complete Slice](../first-complete-slice/README.md), with both `POST` operations working.

## Concepts

"What is available may leave" will be needed by a sale, a transfer, a reservation and a delivery. If each route writes its own `if`, one of them will soon forget the units set aside. If the rule lives in the SQL, you need a database to try it. So the rules of the stock get one file, `app/rules.py`, which receives plain values and gives back a value or a refusal.

Not every check is a rule. Ask what the check needs to know:

| The check | Needs to know | Place |
|---|---|---|
| The quantity is an integer | The body | `schemas.py` |
| A sale has at least 1 unit, and a correction may be negative | What a sale is | `rules.py` |
| 26 units do not leave when 25 are available | The numbers of now, received as values | `rules.py` |
| The balance is never negative, whoever writes | The row | The table, as the last protection |

A refusal is an exception called `NotEnoughUnits`, and not `HTTPException(409)`. The rule says what is wrong with the stock, and `errors.py` decides how HTTP says it. The cost is one more file to open when you follow a request.

## Examples

Bring the tests of the rules and the complete layer rule. The second one also refuses a file of `app` that has no line in it, so create `app/stock.py`, which for now has only its description:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_rules.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_layers.py tests/
```

```python
"""What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
```

Run `python -m pytest -q tests/test_rules.py`: 18 failures, one for each case. Read the cases before the code, because they are the specification. Then add to the end of `app/rules.py`:

```python
def check_units(quantity: int) -> None:
    if quantity < 1:
        raise InvalidRequest("quantity", "The quantity must be at least 1.")


def change_for(reason: str, quantity: int) -> int:
    """Turn what the client says into the change of the balance."""
    if reason == CORRECTION:
        if quantity == 0:
            raise InvalidRequest("quantity", "A correction must change something.")
        return quantity
    check_units(quantity)
    return quantity if reason == PURCHASE else -quantity


def balance_after(balance: int, reserved: int, change: int, sku: str, warehouse: str) -> int:
    """Whatever leaves must be available, also in a correction: units set aside are not available."""
    available = balance - reserved
    if change < 0 and -change > available:
        raise NotEnoughUnits(f"{available} units of {sku} are available in {warehouse}.", available=available)
    return balance + change
```

`change_for` closes a question of M03, a purchase of minus five: the client never chooses the sign, except in a correction.

## Expected results

```text
FAILED tests/test_rules.py::test_a_closed_reservation_stays_closed[released]
FAILED tests/test_rules.py::test_a_closed_reservation_stays_closed[delivered]
2 failed, 16 passed in 0.04s
```

The two that remain are yours. Look at the time: sixteen situations in a few hundredths of a second, with no server and no database, while the five cases of `POST /products` alone needed about one second. Now plant a violation, `from fastapi import HTTPException` in `rules.py`, and run `tests/test_layers.py`:

```text
E       AssertionError: assert ['fastapi.HTT...n', 'fastapi'] == []
FAILED tests/test_layers.py::test_a_layer_does_not_know_the_forbidden_ones[rules.py]
1 failed, 11 passed in 0.04s
```

Remove it. This was run on Linux with PostgreSQL 17 in Docker.

## Common errors

A rule that reads the balance by itself: then it needs a session, and its test needs a database. Repeating `ge=1` for the quantity in the schema: a correction may be negative, so the schema would need to know the reason. A refusal that returns `False`: the caller forgets to look at it, and an exception cannot be forgotten.

## Safety

A rule in one place is also a rule that someone can review. The text of a refusal goes to the client, so it holds only what the client may know: here, the code that was sent and the available quantity.

## Guided activity

1. Write `check_open(state)` until the two cases pass. A reservation can close only from `open`, and the refusal carries the current `state`.
2. No test exists for `check_transfer(origin, destination, quantity)`. Take the refusals of a transfer from `docs/acceptance.md`, choose the ones that need no database, write their test and then the function. The wrong field must be named.
3. In `balance_after`, change `-change > available` to `-change >= available`, and predict which cases fail. Undo it, use `available = balance`, and predict again.
4. Where does each one belong: "the `reference` has at most 40 characters", "a delivery needs an open reservation", "the warehouse exists"?

Compare with the [answer](../answers/README.md#business-rules-in-one-place).

## Summary

Rules receive values and answer with a value or a refusal. They know the stock, and not HTTP or SQL. That is why each one can be tested alone, in no time.

## Navigation

[Guide](../../../README.md) · [Previous: The First Complete Slice](../first-complete-slice/README.md) · [Next: Recording Movements](../recording-movements/README.md)
