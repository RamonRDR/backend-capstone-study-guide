# Transfers and Transactions

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Move stock between warehouses so that both sides change or neither does

## Prerequisites

[Recording Movements](../recording-movements/README.md), with your changes undone and all the tests passing.

## Concepts

`docs/api.md` still has an open question from M02: which reason do the two movements of a transfer have? One option needs nothing new: a sale in North and a purchase in South. Then ask what the report of November would say. Ten lamps that only changed shelves would count as sold, and Marina decides what to buy with that number.

So a transfer gets its own reason, `transfer`. The migration 0003 already lets the table accept it. The client cannot send it to `POST /movements`, because one movement alone would be half of a transfer. Only `POST /transfers` writes it, always in pairs.

R4 says that both sides change or neither does. Each side already has a safe function, `change_balance`. But two safe steps do not make one safe operation. What makes them one is the transaction around both.

## Examples

Copy `tests/test_stock.py` from the milestone again, and this time delete from `def test_units_set_aside_stay_in_the_balance` to the end. Add the route:

```python
@router.post("/transfers", status_code=201, response_model=schemas.RecordedTransfer, responses=refusals(404, 409, 422))
def transfer(body: schemas.NewTransfer, database: Database) -> dict:
    return stock.transfer(database, **body.model_dump())
```

Now a version that is wrong on purpose, at the end of `app/stock.py`. It opens one transaction for each side:

```python
def transfer(engine: Engine, sku: str, origin: str, destination: str, quantity: int) -> dict:
    rules.check_transfer(origin, destination, quantity)
    changes = {origin: -quantity, destination: quantity}
    balances = {}
    for code in changes:
        with transaction(engine) as session:
            balances[code] = change_balance(session, sku, code, changes[code], rules.TRANSFER)[1]
    return {"sku": sku, "quantity": quantity, "origin": origin, "destination": destination,
            "origin_balance": balances[origin], "destination_balance": balances[destination]}
```

Run the tests. Then restart the service, start the data again, and move 10 lamps to a warehouse that does not exist:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/call.py POST /transfers sku=LAMP-E27 origin=NORTH destination=EAST quantity=10
python tools/call.py GET /products/LAMP-E27/balances
python tools/sql.py queries/disagreements.sql
```

Repair it: one transaction, and the loop inside. These lines replace the ones from `balances = {}` to the end of the loop:

```python
    with transaction(engine) as session:
        balances = {code: change_balance(session, sku, code, changes[code], rules.TRANSFER)[1] for code in changes}
```

## Expected results

With the wrong version, run on Linux with PostgreSQL 17 in Docker:

```text
FAILED tests/test_stock.py::test_a_refused_transfer_changes_neither_side[10-NORTH-EAST-expected2]
1 failed, 16 passed in 3.40s

404 {"type":"/problems/not-found","title":"Not found","status":404,"detail":"There is no warehouse EAST."}
200 {"sku":"LAMP-E27","balances":[{"warehouse":"NORTH","quantity":15,"available":15},{"warehouse":"SOUTH","quantity":0,"available":0}]}
product_id  warehouse_id  balance  history
(0 rows)
```

The client reads "refused", and ten lamps are gone. Even `disagreements.sql` finds nothing: North has 15 and its history explains 15. Each side is right alone, and the pair is wrong. Only one of the five refused transfers in the tests shows it, the one that fails at the second side. A test with 26 units fails at the first side and changes nothing in both versions.

After the repair, all 84 tests pass, and the same request leaves North with 25.

## Common errors

Testing only the refusal that comes first: choose one that fails after something was written. "Undoing" by code, with a third movement that gives the lamps back: that code may also fail, and the database already knows how to undo. Calling `record_movement` twice: it opens its own transaction, so it is the wrong version again.

## Safety

After the first transfer, `alembic downgrade 0002` stops with an error, because the old table has no reason `transfer`. That is on purpose: the alternative would be to delete history. Read what a migration does on its way back before you count on it.

## Guided activity

1. Put the wrong version back and lose 10 lamps again. Write a query that finds half transfers, since `disagreements.sql` cannot. Then repair the code, start the data again, make one correct transfer to South, and check that the query returns nothing.
2. Send a movement with `reason=transfer`. Which layer refuses it, and why not only the table?
3. Close the open question in `docs/api.md` and in `docs/domain.md`. Record the option that you refused as a small choice.

Compare with the [answer](../answers/README.md#transfers-and-transactions). For more practice with the idea alone, see [transactions](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m07/transactions/README.md).

## Summary

What must happen together goes inside one transaction, and the caller decides its size. Prove it with a failure in the second step, and look at both sides afterwards.

## Navigation

[Guide](../../../README.md) · [Previous: Recording Movements](../recording-movements/README.md) · [Next: Reservations](../reservations/README.md)
