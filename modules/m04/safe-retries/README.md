# Safe Retries

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Accept the same request twice with a key and change the stock only once

## Prerequisites

[Simultaneous Requests](../simultaneous-requests/README.md), with the lock in place, the pause removed and all the tests passing.

## Concepts

Ana sells 10 lamps, and the network drops before the answer. Did it work? If Ana sends it again and the first one had worked, 20 lamps leave the system. If Ana does not, maybe none left. The service cannot guess either: a second sale of 10 may be another customer.

Only the client knows whether this is the same request. So the client gives it a name, a key, in the header `Idempotency-Key`, and repeats the key with the repetition. The service keeps the key with the request and its answer, in the table `request_keys`. This closes the second open question of M02.

| The key arrives | The service |
|---|---|
| For the first time | Does the work, and saves the answer |
| Again, with the same request | Changes nothing, and gives the saved answer |
| Again, with a different request | Refuses with 422, `key-reused` |

The detail that decides everything: the key and the change enter in the same transaction. Either both exist or neither does. A refused request undoes its key too, so it can be tried again when the stock changes.

The header is optional, so that a person can use the service by hand. The cost is that a client without a key has no protection, and that the table grows. The name is known from other APIs, and an [IETF draft](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) describes it, but it is not a finished standard.

## Examples

Now copy the complete `tests/test_stock.py` of the milestone and delete nothing. Run it: three tests about keys fail. In `app/stock.py`, import `Callable` from `collections.abc`, and `RequestKey` from `app.models`. Then write `once` as the first function:

```python
def once(session: Session, key: str | None, request: dict, work: Callable[[], dict]) -> dict:
    """Do the work, or give the saved answer when the same key was already used for the same request.

    The key enters in the same transaction as the change. A second request with the same key waits here
    until the first one ends. A refused request leaves no key behind, because everything is undone.
    """
    if key is None:
        return work()
    new = insert(RequestKey).values(key=key, request=request).on_conflict_do_nothing().returning(RequestKey.key)
    if session.scalar(new) is None:
        saved = session.execute(select(RequestKey.request, RequestKey.answer).where(RequestKey.key == key)).one()
        if saved.request != request:
            raise rules.KeyReused("This key was already used for a different request.")
        return saved.answer
    answer = work()
    session.execute(update(RequestKey).where(RequestKey.key == key).values(answer=answer))
    return answer
```

`record_movement` now hands its work to `once`, inside the transaction:

```python
def record_movement(engine: Engine, sku: str, warehouse: str, reason: str, quantity: int, key: str | None = None) -> dict:
    change = rules.change_for(reason, quantity)

    def work() -> dict:
        movement, balance = change_balance(session, sku, warehouse, change, reason)
        return {"id": movement, "sku": sku, "warehouse": warehouse, "change": change, "reason": reason, "balance": balance}

    with transaction(engine) as session:
        return once(session, key, {"movement": [sku, warehouse, reason, quantity]}, work)
```

And the route receives the header. `Key` is already defined at the top of `routes.py`:

```python
def record_movement(body: schemas.NewMovement, database: Database, key: Key = None) -> dict:
    return stock.record_movement(database, **body.model_dump(), key=key)
```

Run the tests, restart the service, start the data again, and send:

```bash
python tools/call.py POST /movements Idempotency-Key=till-1-0042 sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
python tools/call.py POST /movements Idempotency-Key=till-1-0042 sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
python tools/call.py POST /movements Idempotency-Key=till-1-0042 sku=LAMP-E27 warehouse=NORTH reason=sale quantity=9
python tools/call.py GET /products/LAMP-E27/balances
```

## Expected results

All 100 tests pass. Run on Linux with PostgreSQL 17 in Docker:

```text
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
422 {"type":"/problems/key-reused","title":"The key belongs to another request","status":422,"detail":"This key was already used for a different request."}
200 {"sku":"LAMP-E27","balances":[{"warehouse":"NORTH","quantity":15,"available":15},{"warehouse":"SOUTH","quantity":0,"available":0}]}
```

The two first answers are the same, also in the `id`: there is one sale. When both arrive together, the second one waits at the insert of the key until the first one ends. One test sends the same key 20 times at once, and one lamp leaves.

## Common errors

A new key for each attempt: the service sees two different requests. The same key for the whole day: the second sale receives the answer of the first, or 422. Using the time as the key: two tills can choose the same second. Saving only the key and not the answer: the client learns that it worked, and not how many units are left.

## Safety

A key is not a password, and it proves nothing about who sends it. Still, whoever repeats the key and the body of another person receives that person's answer. A client should use a value that is hard to guess, such as a UUID. The short keys here are only easier to read.

## Guided activity

1. Lose a real answer. In the route `record_movement`, keep the result in `answer`, add `__import__("time").sleep(11)` and only then return it. The client gives up after 10 seconds. Sell 5 cables with the key `till-1-0044`, and look at the balance of `CABLE-10`. Remove the pause, restart, and send the same command. Predict each result.
2. In each case, should the client use the same key or a new one? Another customer wants the same 10 lamps. The answer was 503. The answer was 409, and a new purchase has just arrived. The answer was 422 because the quantity was 0, and now it is corrected.
3. Someone on the team wants to save the key in its own transaction, before the work, "so that it is never lost". What happens if the service stops between the two?
4. Give the key to `transfer` and `reserve` too, and to their routes. Write decision 0005 and close the question in `docs/api.md`. Why do release and deliver need no key?

Compare with the [answer](../answers/README.md#safe-retries). For the general idea, see [idempotency keys](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m04/idempotency-keys/README.md).

## Summary

The client names a request, and the service remembers the name and the answer in the same transaction as the change. A repetition is then harmless, and a refusal can be tried again.

## Navigation

[Guide](../../../README.md) · [Previous: Simultaneous Requests](../simultaneous-requests/README.md) · [Next: Lists and Reports](../lists-and-reports/README.md)
