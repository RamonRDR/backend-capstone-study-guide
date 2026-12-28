# Seed Data

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Load fictional data that can be loaded again without duplicates

## Prerequisites

[The First Migration](../first-migration/README.md), with the first terminal at migration 0001.

## Concepts

Empty tables cannot be shown to Marina, and nobody can check a query against them. You need sample data: small, invented, and with numbers that you can add up by hand. Three histories are enough, if they include a sale, a correction, a balance that reached zero and a product that never entered.

The loader will run more than once: on another machine, after a doubt, by mistake. The second run must add nothing. For products and warehouses this is easy, because the `sku` and the `code` are unique: `ON CONFLICT DO NOTHING` skips a row that is already there.

A movement has no such key. Two equal sales are two real sales, so the database cannot recognize a repeated one. Something else must decide, and here it is the row of the balance: its key is the pair, so it can be inserted only once. If the insert of the balance worked, this history is new and its movements enter. If the balance was already there, its history was too, and the loader skips it.

This works because the balance and its movements enter in one transaction. The cost is that the loader never updates anything: a new name in the file does not reach a product that is already in the database.

## Examples

Copy `app/seed.py` from the milestone. The dictionaries at the top are only data. Read the function `seed`, whose second half is this:

```python
    for (sku, code), history in HISTORY.items():
        place = {"product_id": products[sku], "warehouse_id": warehouses[code]}
        balance = insert(Balance).values(**place, quantity=sum(change for change, _, _ in history))
        # The row of the balance decides: when it already exists, its history does too.
        if session.scalar(balance.on_conflict_do_nothing().returning(Balance.product_id)) is None:
            continue
        for change, reason, moment in history:
            session.add(Movement(**place, change=change, reason=reason, created_at=datetime.fromisoformat(moment)))
            added += 1
        session.flush()
    return added
```

`RETURNING` answers with the row that was inserted. When nothing was inserted there is no answer, and `session.scalar` gives `None`. The balance is the sum of its own history, so the two cannot start in disagreement.

Copy the tests too. The new `conftest.py` creates a schema called `stockhouse_tests`, applies the migrations in it and deletes it at the end, so the tests never touch your data:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.2/app/seed.py app/seed.py
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/conftest.py tests/conftest.py
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/test_database.py tests/test_database.py
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/test_service.py tests/test_service.py
python -m app.seed
python -m app.seed
python tools/sql.py "SELECT * FROM balances ORDER BY product_id, warehouse_id"
python tools/sql.py queries/disagreements.sql
python -m pytest -q
```

## Expected results

Run on Linux with PostgreSQL 17 in Docker. The time of the tests changes at each run:

```text
7 movements added.
0 movements added.
product_id  warehouse_id  quantity
1           1             25
1           2             0
2           1             65
(3 rows)
product_id  warehouse_id  balance  history
(0 rows)
..........................                                               [100%]
26 passed in 1.70s
```

Check one by hand: lamps in North are 40, minus 12, minus 3, which is 25. The new `tests/test_database.py` also tries to break each rule of the tables, and expects the name of the constraint. That covers what `alembic check` does not see.

## Common errors

Asking first "is there any movement?" and then loading: two runs at the same time both read "no". Deleting everything at the start of the loader, so that it always works: one run in the wrong database deletes real work. Random data: nobody knows the right answer of a query. Putting sample data in a migration: it would reach the real database too.

## Safety

Never copy a real spreadsheet "only for the tests". Names and prices then live in the repository forever. Everything here is invented, including the dates.

## Guided activity

Use the lab terminal, with the schema at `upgrade head`. If you are not sure of its state, drop and create it again as in the last lesson. Write each prediction first.

1. Run `python -m app.seed`. Then sell 5 lamps of North and change a name, with the commands below. What will a second `python -m app.seed` change?

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT product_id, warehouse_id, -5, 'sale' FROM balances WHERE quantity = 25; UPDATE balances SET quantity = 20 WHERE quantity = 25"
python tools/sql.py "UPDATE products SET name = 'Lamp' WHERE sku = 'LAMP-E27'"
```

2. Now replace the `continue` of `seed` with `pass`, and run it once more. How many lines will `disagreements.sql` return? The history has three places, so look carefully at the one that is missing.
3. Run the tests with the defect. Which one finds it? Put the `continue` back.

Compare with the [answer](../answers/README.md#seed-data).

## Summary

Sample data is small, invented and checked by hand. It loads again without duplicates because a key decides, and where the rows have no key, the balance decides for them.

## Navigation

[Guide](../../../README.md) · [Previous: The First Migration](../first-migration/README.md) · [Next: Queries for Real Questions](../queries-for-real-questions/README.md)
