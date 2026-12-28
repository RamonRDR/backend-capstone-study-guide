# M04: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## The First Complete Slice

1. The test of the repeated code needs only one more case in its list. The other one is new:

```python
def test_a_new_warehouse(shop):
    body = {"code": "EAST", "name": "East"}
    response = shop.post("/warehouses", json=body)
    assert (response.status_code, response.json()) == (201, body)


@pytest.mark.parametrize(("path", "body"), [
    ("/products", {"sku": "LAMP-E27", "name": "Again"}), ("/warehouses", {"code": "NORTH", "name": "Again"})])
```

In `app/catalog.py`, import also `Warehouse`:

```python
def add_warehouse(engine: Engine, code: str, name: str) -> dict:
    with transaction(engine) as session:
        new = insert(Warehouse).values(code=code, name=name).on_conflict_do_nothing(index_elements=["code"])
        if session.scalar(new.returning(Warehouse.id)) is None:
            raise AlreadyExists(f"There is already a warehouse {code}.")
    return {"code": code, "name": name}
```

And in `app/routes.py`:

```python
@router.post("/warehouses", status_code=201, response_model=schemas.Warehouse)
def add_warehouse(body: schemas.Warehouse, database: Database) -> dict:
    return catalog.add_warehouse(database, **body.model_dump())
```

```text
39 passed in 3.84s
```

The two functions look almost equal. Leave them. One function for both would need the table and the column as parameters, and would be harder to read than twelve repeated lines.

2. No. All the tests pass with the version of your colleague, because each test sends one request at a time. With a pause between its two steps and two equal requests together, one received 201 here and the other ended in an `IntegrityError`, which a client sees as 500. Both searches found nothing, and the constraint stopped the second `INSERT`. The data stays right, but the answer is a crash in place of a useful 409. With `ON CONFLICT`, the same two requests received 201 and 409.

3. For example: "`POST /products` and `POST /warehouses`: 201, 409, 422, since 0.3. They entered after the first plan, because R1 asked for them and no story began with a new product." A good entry has the success, both refusals and the reason, so that nobody thinks that the plan always had them.

[Back to the lesson](../first-complete-slice/README.md)

## Business Rules in One Place

1 and 2. The functions of the milestone:

```python
def check_transfer(origin: str, destination: str, quantity: int) -> None:
    check_units(quantity)
    if origin == destination:
        raise InvalidRequest("destination", "The destination must be another warehouse.")


def check_open(state: str) -> None:
    """A reservation leaves the state "open" once, and never comes back."""
    if state != OPEN:
        raise ReservationClosed(f"The reservation was already {state}.", state=state)
```

One possible test for the transfer. "Move 26" needs the balance and "a warehouse that does not exist" needs the table, so they are not here:

```python
@pytest.mark.parametrize(("destination", "quantity", "field"), [("NORTH", 10, "destination"), ("SOUTH", 0, "quantity")])
def test_a_transfer_that_never_makes_sense(destination, quantity, field):
    rules.check_transfer("NORTH", "SOUTH", 1)
    with pytest.raises(rules.InvalidRequest) as refusal:
        rules.check_transfer("NORTH", destination, quantity)
    assert refusal.value.extra["errors"][0]["field"] == field
```

Its second line sends a correct transfer. Without it, a function that refuses everything could pass.

3. With `>=`, the two cases that take exactly what is available fail: 25 of 25, and 5 of 25 with 20 set aside. With `available = balance`, only one case fails: 10 of 25 with 20 set aside. Marina would see the first defect as "I cannot sell the last lamp", and the second one as a customer whose reserved lamps are gone.

4. The length is shape: `schemas.py`, and the column of the table repeats it. The open reservation is a rule, which receives the state as a value. The existence of a warehouse is a search: `catalog.py` does it, and it only borrows the refusal `NotFound` from `rules.py`.

[Back to the lesson](../business-rules-in-one-place/README.md)

## Recording Movements

1. Four of the six examples have a test:

| Example | Test |
|---|---|
| Withdraw 10 | `test_a_sale_leaves_one_line_in_the_history` |
| Withdraw 25 | `test_the_last_unit_can_be_sold` |
| Withdraw 26 | `test_a_refused_sale_changes_nothing` |
| 10, with 20 set aside | None: nothing can be set aside yet |
| 0 or -5 | `test_a_quantity_that_makes_no_sense` |
| 20 sellers and 5 lamps | None: nothing makes the second seller wait |

The last line is a known defect of today's version. Write it down: it is the reason of the lesson [Simultaneous Requests](../simultaneous-requests/README.md).

2. The answers are 201 with balance 8, 201 with balance 7, 422, 404 and 409 with 0 available. The balances:

```text
product_id  warehouse_id  quantity
1           1             15
1           2             0
2           1             65
3           2             7
(4 rows)
```

The last sale had already inserted a balance of 0 for the switch in North, inside its transaction. The refusal undid that too, so there is no line for it.

3. The client receives `500 Internal Server Error`. North still has 15 lamps, `disagreements.sql` returns no line, and the history did not grow. The update of the balance happened, and the transaction threw it away. The answer is plain text and not the format of M02, because nobody planned this error. M05 adds a handler for such cases.

4. The service calculates the new balance and answers 0, which is what the test reads. The table still says 25. The fixture finds the difference between the table and its history:

```text
ERROR tests/test_stock.py::test_the_last_unit_can_be_sold - assert [(1, 1, 25...
2 failed, 9 passed, 3 errors in 1.91s
```

A correct answer about wrong data is a common way for a defect to hide. After a change, look at the state and not only at the answer.

[Back to the lesson](../recording-movements/README.md)

## Transfers and Transactions

1. The two sides of a transfer always add up to zero, so the query adds up what should cancel:

```sql
-- Do the two sides of every transfer add up to zero? A correct database returns no line.
SELECT product_id, sum(change) AS missing
FROM movements
WHERE reason = 'transfer'
GROUP BY product_id
HAVING sum(change) <> 0;
```

```text
product_id  missing
1           -10
(1 rows)
```

After the repair and a transfer to South, it returns `(0 rows)`. The query has a limit: one half that loses 10 and another that gains 10 would cancel. It is a good alarm and not a proof. The transaction is what prevents the problem.

2. The schema refuses it, with 422 and the message `Input should be 'purchase', 'sale' or 'correction'`. The table must accept `transfer`, because the service writes it. Only the edge of the API knows that it came from a client.

3. For example, in the domain: "reason: `purchase`, `sale`, `correction` or `transfer`. A client never sends `transfer`". And the small choice: "A transfer has a reason of its own. Other option: a sale and a purchase. Reason: the report of what was sold would count boxes that never left the shop." Your text is good if it names the option, says which number would be wrong, and leaves no open question behind.

[Back to the lesson](../transfers-and-transactions/README.md)

## Reservations

1. Only the first line of the table is accepted:

| State now | Release | Deliver |
|---|---|---|
| `open` | 200, `released` | 200, `delivered` |
| `released` | 409, state `released` | 409, state `released` |
| `delivered` | 409, state `delivered` | 409, state `delivered` |

For example, releasing a reservation that was already delivered:

```text
409 {"type":"/problems/reservation-closed","title":"The reservation is closed","status":409,"detail":"The reservation was already delivered.","state":"delivered"}
```

2. It answers 409, not enough units. The reservation is still open when the sale asks, so its own 20 units are set aside against itself, and only 5 are available. Three tests fail:

```text
3 failed, 22 passed in 5.00s
```

With a reservation of 5, the wrong order would pass. The order inside a transaction matters for the rules, even if nobody outside sees the middle.

3. It answers 409, with 5 available. The choice is on purpose. If the correction passed, 20 units would be promised and 19 would exist, and the service would have decided in silence that some customer goes without. A person must decide who waits: release a reservation, correct, and set aside again what still fits. The price is that the system keeps a wrong balance until someone does it.

The small choice: "A correction also respects the units set aside. Other option: accept it, and let the available quantity go below zero. Reason: someone must decide which customer waits." The opposite choice is also defensible, if your text says who finds out, and how, that a promise cannot be kept.

4. The refusal now carries `state`, so the client often needs no second request. And `GET /reservations/{id}` exists. The old advice had no address, because the plan of M02 had no operation that reads one reservation. A good correction adds the operation with 200, 404 and 422, and changes the advice to "look at `state`: it was already released or delivered".

[Back to the lesson](../reservations/README.md)

## Simultaneous Requests

1. Both runs sell 5 units and leave 0. Without options:

```text
units before:          5
sellers at once:       20
sales accepted:        5
sold without stock:    0
balance in the table:  0
```

The run with 5 sellers was the most dangerous one in M01, because it accepted the right number of sales and left 4 in the table. Now it leaves 0. The price is time: 20 sellers took 1.4 s here, against 0.5 s of the wrong version.

Without the transaction, 20 sales are accepted again. With autocommit, each statement is a transaction of its own, so the lock ends together with the `SELECT`, before the seller decides. A lock is worth as much as the transaction that holds it.

2. One transfer locks North and wants South, while the other locks South and wants North. Each waits for the other forever: a deadlock. PostgreSQL notices after about one second, which is its default, and stops one of the two. The log of the server says `deadlock detected`, and `transaction` turns the error into 503, "nothing was changed, try again later". The four runs here took 6 to 8 seconds.

The stock stayed right, but honest requests were refused. The word is `sorted`: every transfer now locks its rows in the order of the codes, so nobody holds the second row while waiting for the first:

```python
        # Always in the order of the codes: two transfers in opposite directions never wait for each other.
        balances = {code: change_balance(session, sku, code, changes[code], rules.TRANSFER)[1] for code in sorted(changes)}
```

```text
1 passed, 26 deselected in 0.69s
```

3. An example, shortened: "The experiment of the first week sold 20 units when there were 5. We could trust the `CHECK` of the table, use one `UPDATE` with the condition inside, use `SERIALIZABLE`, or lock the row before reading it. We chose the lock: the rule stays in Python, where it is tested alone. Requests for the same product in the same warehouse wait for each other, so the transaction must be short. If one product becomes so busy that the queue hurts, look at the single `UPDATE` again." The complete page is in `stockhouse/0.3/docs/decisions`.

A good page also says what nobody will notice: a new function that forgets the lock. Only a test with simultaneous requests finds it, and M06 makes that test independent of luck.

[Back to the lesson](../simultaneous-requests/README.md)

## Safe Retries

1. The client knows nothing, and the sale happened: North has 60 cables. The repetition changes nothing and brings the lost answer. The `id` may be different for you:

```text
no answer: did it work or not?
200 {"sku":"CABLE-10","balances":[{"warehouse":"NORTH","quantity":60,"available":60},{"warehouse":"SOUTH","quantity":0,"available":0}]}
201 {"id":9,"sku":"CABLE-10","warehouse":"NORTH","change":-5,"reason":"sale","balance":60}
```

The saved `balance` is the one of that moment. If other sales came in between, it is old, and it still answers the question "did my sale work?".

2. Another customer: a new key, because it is another sale. After 503: the same key, because the client may not know what happened. After 409: the same key works, because the refusal did not use it, and the request is decided again with the stock of now. After 422: the body changed, so it is another request. The old key was not used and would work, but the simple rule is one key for each body.

3. The key exists, the sale does not, and there is no saved answer. Every repetition finds the key and believes that the work was done, so the sale is lost and nobody knows. In the opposite order, the sale exists without its key, and the repetition sells twice. One transaction is the only order without a bad moment.

4. This is the end of `transfer`, after `changes`. `reserve` changes in the same way, and both routes receive `key: Key = None`:

```python
    def work() -> dict:
        # Always in the order of the codes: two transfers in opposite directions never wait for each other.
        balances = {code: change_balance(session, sku, code, changes[code], rules.TRANSFER)[1] for code in sorted(changes)}
        return {"sku": sku, "quantity": quantity, "origin": origin, "destination": destination,
                "origin_balance": balances[origin], "destination_balance": balances[destination]}

    with transaction(engine) as session:
        return once(session, key, {"transfer": [sku, origin, destination, quantity]}, work)
```

Compare with the milestone, or copy its two files if you got lost. Only spaces and comments should be different:

```bash
git diff --no-index ../backend-capstone-study-guide/stockhouse/0.3/app/stock.py app/stock.py
git diff --no-index ../backend-capstone-study-guide/stockhouse/0.3/app/routes.py app/routes.py
```

Release and deliver are protected by the state: the second request does not find the reservation open, and receives 409 with the `state`. The client then knows that it was done. The page of the decision is good if it says why the service does not guess, why the header is optional, why the key and the change are in one transaction, and who cleans the table. In the milestone, old keys are deleted by hand.

[Back to the lesson](../safe-retries/README.md)

## Lists and Reports

1. Three requests with 2, which bring 2, 2 and 1. One request with 5, and one with 6. With 5, the sixth row does not exist, so `next` is `null` and the client stops. Without the extra row, a service that sees a full page can only guess: if it answers "maybe there is more", the client with 5 makes a second, empty request. With 2 and 6, the last page is not full, so nothing changes.

2. The function `page` never sees an extra row, so `next` is always `null`. The client believes that the first page is everything and loses the rest without any error:

```text
FAILED tests/test_catalog.py::test_pages_give_each_item_once[1] - AssertionEr...
FAILED tests/test_catalog.py::test_pages_give_each_item_once[2] - AssertionEr...
FAILED tests/test_catalog.py::test_pages_give_each_item_once[3] - assert [-20...
FAILED tests/test_catalog.py::test_a_sale_between_two_pages_repeats_nothing
4 failed, 14 passed in 3.23s
```

With limits 5 and 6 the test passes, because the whole list fits in one page. A test of pages needs a limit smaller than the list.

3. An example: "The switches ended, and only 5 cables are free, because 60 are promised to an order, so look at these two first. The list does not know how fast each product sells or how many you want to keep, so tell us a minimum if you want a warning." A good message uses `available` and not only `quantity`, says what to do, and does not promise what the service cannot know.

4. The end of each command, run on Linux with PostgreSQL 17 in Docker:

```text
111 passed in 14.22s
Milestone 0.3, database running: 0 problem(s).
```

The number of tests depends on the ones that you wrote. The last command names only files that you changed on purpose, such as `settings.py`, with the spaces around the address from M00, and maybe `__pycache__` folders. The checker sold 10 units with 30 simultaneous requests, so Q1 is now proven from the outside too. To remove its data, use `start-again.sql` and the seed.

Your documents are good if each example of the acceptance page has a test, if the contract names the thirteen operations, and if the list of open questions is empty.

[Back to the lesson](../lists-and-reports/README.md)
