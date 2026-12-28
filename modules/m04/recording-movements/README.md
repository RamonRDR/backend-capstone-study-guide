# Recording Movements

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Record entries and withdrawals and refuse the ones that break a rule

## Prerequisites

[Business Rules in One Place](../business-rules-in-one-place/README.md), with all the rules written and tested, and your `docs/acceptance.md` of M01 open.

## Concepts

A sale writes in two places: the balance goes down, and the history gets a line. You decided this in M02, and in M03 you saw what happens when only one of them changes. Now the service must make it impossible.

Every change of the stock follows the same steps, in one transaction:

1. Find the product and the warehouse, or refuse.
2. Read the balance.
3. Ask the rule, which gives the new balance or refuses.
4. Write the balance and the movement.

One function, `change_balance`, does all four, and it is the only door to the table `balances`. It receives the session and does not open one. So whoever calls it decides what else belongs to the same transaction. The next lesson needs exactly that.

A refusal is an exception that crosses `transaction`, and the exception undoes everything. Therefore a refused request leaves no trace, even if something was already written.

## Examples

Copy three files:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.3/app/catalog.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/routes.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_stock.py tests/
```

`catalog.py` already brings the lists, which the last lesson explains. In `routes.py`, delete everything from `@router.post("/movements"` to the end. In `test_stock.py`, delete everything from `def test_a_transfer_changes_both_sides` to the end. The parts come back lesson by lesson. Run the tests, see the 11 failures, and complete `app/stock.py` below its description:

```python
from sqlalchemy import Engine, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app import rules
from app.catalog import product_id, warehouse_id
from app.database import transaction
from app.models import Balance, Movement


def read_balance(session: Session, product: int, warehouse: int) -> int:
    """Read the balance, and start it with 0 when the product was never here."""
    here = {"product_id": product, "warehouse_id": warehouse}
    session.execute(insert(Balance).values(**here, quantity=0).on_conflict_do_nothing())
    return session.scalars(select(Balance.quantity).filter_by(**here)).one()


def change_balance(session: Session, sku: str, code: str, change: int, reason: str) -> tuple[int, int]:
    """Change one balance and add its line to the history. Return the number of the movement and the new balance."""
    product, warehouse = product_id(session, sku), warehouse_id(session, code)
    balance = read_balance(session, product, warehouse)
    after = rules.balance_after(balance, 0, change, sku, code)
    session.execute(update(Balance).filter_by(product_id=product, warehouse_id=warehouse).values(quantity=after))
    movement = session.scalar(insert(Movement).values(
        product_id=product, warehouse_id=warehouse, change=change, reason=reason).returning(Movement.id))
    return movement, after


def record_movement(engine: Engine, sku: str, warehouse: str, reason: str, quantity: int) -> dict:
    change = rules.change_for(reason, quantity)
    with transaction(engine) as session:
        movement, balance = change_balance(session, sku, warehouse, change, reason)
    return {"id": movement, "sku": sku, "warehouse": warehouse, "change": change, "reason": reason, "balance": balance}
```

The `0` in `balance_after` is the number of units set aside, which nobody can do yet. Add the route to the end of `app/routes.py`:

```python
@router.post("/movements", status_code=201, response_model=schemas.RecordedMovement, responses=refusals(404, 409, 422))
def record_movement(body: schemas.NewMovement, database: Database) -> dict:
    return stock.record_movement(database, **body.model_dump())
```

JSON inside a command line breaks in some shells, so make a small client, `tools/call.py`, and use it until the end of the module:

```python
"""Send one request to the local service, and print its answer.

    python tools/call.py POST /products sku=PLUG-3 "name=Plug, 3 pins"
"""
import json
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

method, path, *pairs = sys.argv[1:]
body, headers = {}, {"Content-Type": "application/json"}
for pair in pairs:
    name, _, value = pair.partition("=")
    if name == "Idempotency-Key":
        headers[name] = value
    else:
        body[name] = int(value) if value.lstrip("-").isdigit() else value
data = json.dumps(body).encode() if method == "POST" else None
try:
    answer = urlopen(Request("http://127.0.0.1:8000" + path, data, headers, method=method), timeout=10)
except HTTPError as refusal:
    answer = refusal
except TimeoutError:
    raise SystemExit("no answer: did it work or not?")
print(answer.status, answer.read().decode())
```

Create also `tools/start-again.sql`, so that each lesson starts from the known numbers:

```sql
-- Empty every table of the practice database. Then run: python -m app.seed
TRUNCATE products, warehouses, balances, movements, reservations, request_keys RESTART IDENTITY;
```

Run the tests, restart the service and sell. The commands are the same in PowerShell:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=16
python tools/sql.py queries/what-happened.sql
```

## Expected results

All 78 tests pass. The two answers and the history, run on Linux with PostgreSQL 17 in Docker:

```text
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"15 units of LAMP-E27 are available in NORTH.","available":15}
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
2026-12-28  sale        -10     15
(4 rows)
```

The refused sale is nowhere. After each test of `test_stock.py`, a fixture also runs `disagreements.sql`, your query of M03, so no test can leave a balance without its explanation.

## Common errors

Calling `commit` inside `change_balance`: the second write is then outside the transaction. Changing `balances` from another function "only this time": the history loses a line. "No module named 'app.stock'" or an old answer: the service was not restarted. Different numbers from the lesson: run `start-again.sql` and the seed.

## Safety

`start-again.sql` deletes every row of the six tables, in the database of `STOCKHOUSE_DATABASE_URL`. It is for the practice database only. Never keep such a file in the folder of a service whose address could point to real data.

## Guided activity

1. For each example of the withdrawal in your `docs/acceptance.md`, write the name of the test that proves it. Which ones have no test yet, and what is missing in the service?
2. Predict the status of each request, and the balances at the end. The switch was never in any warehouse:

```bash
python tools/call.py POST /movements sku=SWITCH-1 warehouse=SOUTH reason=purchase quantity=8
python tools/call.py POST /movements sku=SWITCH-1 warehouse=SOUTH reason=correction quantity=-1
python tools/call.py POST /movements sku=SWITCH-1 warehouse=SOUTH reason=sale quantity=-1
python tools/call.py POST /movements sku=SWITCH-1 warehouse=EAST reason=purchase quantity=8
python tools/call.py POST /movements sku=SWITCH-1 warehouse=NORTH reason=sale quantity=1
python tools/sql.py "SELECT * FROM balances ORDER BY product_id, warehouse_id"
```

3. Put `raise RuntimeError("the power went out")` between the two writes of `change_balance`, restart and sell 5 lamps. What does the client receive, and what do the two tables say? Undo it.
4. Delete the line that updates the balance and run `tests/test_stock.py`. The test of the last unit passes and still ends with an error. Why? Undo it.

Compare with the [answer](../answers/README.md#recording-movements).

## Summary

Find, read, ask the rule, write both. One function does it, one transaction holds it, and a refusal undoes everything.

## Navigation

[Guide](../../../README.md) · [Previous: Business Rules in One Place](../business-rules-in-one-place/README.md) · [Next: Transfers and Transactions](../transfers-and-transactions/README.md)
