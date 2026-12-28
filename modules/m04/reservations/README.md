# Reservations

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Model a reservation by its states and allow only the valid changes between them

## Prerequisites

[Transfers and Transactions](../transfers-and-transactions/README.md), with the repaired transfer and all the tests passing.

## Concepts

A customer will come on Friday for 20 lamps. They are still on the shelf, and nobody may sell them. A reservation is this promise. What makes it difficult is that it changes with time, and that some changes make no sense, such as delivering twice.

So give it states, and write every change that is valid. Everything outside the table is refused:

| From | To | What happens to the stock |
|---|---|---|
| Nothing | `open` | The balance stays, and the units stop being available |
| `open` | `released` | The units are available again |
| `open` | `delivered` | The units leave, and the history gets a sale |

Available is the balance minus the open reservations. It is calculated at each request and never stored, so there is no third number that could disagree. The cost is one more sum each time, and the index on the open reservations keeps it small.

## Examples

Copy `tests/test_stock.py` again, and delete from `def test_a_repeated_request_changes_the_stock_once` to the end. In `app/stock.py`, import `func` from `sqlalchemy`, and `Product`, `Reservation` and `Warehouse` from `app.models`. Add this function above `change_balance`:

```python
def reserved_units(session: Session, product: int, warehouse: int) -> int:
    return session.scalar(select(func.coalesce(func.sum(Reservation.quantity), 0)).filter_by(
        product_id=product, warehouse_id=warehouse, state=rules.OPEN))
```

Inside `change_balance`, the `0` of the rule becomes the real number. Now sales, transfers and corrections respect the reservations, with one change:

```python
    after = rules.balance_after(balance, reserved_units(session, product, warehouse), change, sku, code)
```

To set units aside, ask the same rule if they could leave, and record the promise in place of the change:

```python
def reserve(engine: Engine, sku: str, warehouse: str, quantity: int, reference: str) -> dict:
    rules.check_units(quantity)
    with transaction(engine) as session:
        place = {"product_id": product_id(session, sku), "warehouse_id": warehouse_id(session, warehouse)}
        balance = read_balance(session, *place.values())
        # The balance does not change. The rule only says whether these units could leave.
        rules.balance_after(balance, reserved_units(session, *place.values()), -quantity, sku, warehouse)
        number = session.scalar(insert(Reservation).values(
            **place, quantity=quantity, reference=reference).returning(Reservation.id))
    return {"id": number, "sku": sku, "warehouse": warehouse, "quantity": quantity,
            "reference": reference, "state": rules.OPEN}
```

Then copy the end of the `app/stock.py` of the milestone, from `def read_reservation` on. The first two functions only read. The last one is the table of states, as code:

```python
def close_reservation(engine: Engine, number: int, state: str) -> dict:
    """Release or deliver. The state is the protection against a repetition: only one request finds it open."""
    with transaction(engine) as session:
        found = read_reservation(session, number, lock=True)
        rules.check_open(found["state"])
        session.execute(update(Reservation).where(Reservation.id == number).values(state=state))
        if state == rules.DELIVERED:
            # From here on these units are not set aside any more, so they are available to leave.
            change_balance(session, found["sku"], found["warehouse"], -found["quantity"], rules.SALE)
        return found | {"state": state}
```

The next lesson explains `lock=True`. In `app/routes.py`, add the first route, and copy the last three of the milestone, from `@router.get("/reservations/{id}"` to the end:

```python
@router.post("/reservations", status_code=201, response_model=schemas.Reservation, responses=refusals(404, 409, 422))
def reserve(body: schemas.NewReservation, database: Database) -> dict:
    return stock.reserve(database, **body.model_dump())
```

```bash
python -m pytest -q
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/call.py POST /reservations sku=LAMP-E27 warehouse=NORTH quantity=20 reference=ORDER-7
python tools/call.py GET /products/LAMP-E27/balances
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
```

## Expected results

All 92 tests pass. Restart the service before the last three commands. Run on Linux with PostgreSQL 17 in Docker:

```text
201 {"sku":"LAMP-E27","warehouse":"NORTH","quantity":20,"reference":"ORDER-7","id":1,"state":"open"}
200 {"sku":"LAMP-E27","balances":[{"warehouse":"NORTH","quantity":25,"available":5},{"warehouse":"SOUTH","quantity":0,"available":0}]}
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"5 units of LAMP-E27 are available in NORTH.","available":5}
```

The shelf has 25, and a seller may offer 5. This is the example that the walkthrough of M02 used to find a hole in the steps of a withdrawal.

## Common errors

Taking the units out of the balance when they are set aside: the shelf and the system disagree until Friday, and a release needs an invented movement. Two columns, `is_released` and `is_delivered`: they allow both to be true, while one `state` cannot. Deleting a closed reservation: nobody can tell what happened to the order.

## Safety

`reference` holds the number of an order, never the name or the telephone of the customer. The schema says so in the contract, but it cannot check it. If someone writes a name there, it reaches every backup.

## Guided activity

1. Fill in the answer of each operation for each state, and prove two cells with `tools/call.py`:

| State now | Release | Deliver |
|---|---|---|
| `open` | | |
| `released` | | |
| `delivered` | | |

2. In `close_reservation`, move the line that updates the state below the `if`. Predict what a delivery of 20 from 25 answers, and then run the tests. Undo it.
3. North has 25 lamps, 20 of them set aside. Someone counts the shelf and finds only 19. What does the service answer to a correction of -6? Is that right? Say what the person must do, and record the choice.
4. Your `docs/api.md` tells a client who receives `reservation-closed` to read the reservation again. Which two things of today improve that advice? Correct the page.

Compare with the [answer](../answers/README.md#reservations).

## Summary

List the states and the valid changes, and refuse everything else with the current state in the answer. Units set aside stay in the balance and are not available, for any kind of exit.

## Navigation

[Guide](../../../README.md) · [Previous: Transfers and Transactions](../transfers-and-transactions/README.md) · [Next: Simultaneous Requests](../simultaneous-requests/README.md)
