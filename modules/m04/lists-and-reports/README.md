# Lists and Reports

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Page a growing list without repeating or losing items

## Prerequisites

[Safe Retries](../safe-retries/README.md), with the key in the three operations, no pause in the code and all the tests passing.

## Concepts

The history only grows, so no answer may contain all of it. A page is a part of the list with a way to ask for the next one. The usual way is to count lines: "skip 2, give me 2", which is `OFFSET` in SQL. While someone reads page one, a sale adds a line at the top. Everything moves down one place, and page two repeats a line that was already shown. If lines could leave the list, some would be lost.

Instead of a count, keep a position: "give me 2 after the movement 4". New lines at the top do not change what comes after 4. The answer brings `next`, and the client sends it back as `after`, without knowing what it means.

How does the service know that there is a next page? It reads one row more than asked. If the extra row exists, there is more, and it is not shown. A second query to count everything is not needed.

The price: nobody can jump to page 7, the order must use something unique, and the lines that arrive after you started are not in your pages.

## Examples

First see the problem in SQL, with a sale between two pages of the history of the lamp. After a new start, its `product_id` is 1:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/sql.py "SELECT id, change, reason FROM movements WHERE product_id = 1 ORDER BY id DESC LIMIT 2"
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=1
python tools/sql.py "SELECT id, change, reason FROM movements WHERE product_id = 1 ORDER BY id DESC LIMIT 2 OFFSET 2"
python tools/sql.py "SELECT id, change, reason FROM movements WHERE product_id = 1 AND id < 4 ORDER BY id DESC LIMIT 2"
```

Your `app/catalog.py` has done it by position since [Recording Movements](../recording-movements/README.md). Read the two pieces again:

```python
def page(rows: list, limit: int, position: str) -> dict:
    """Read one row more than asked: when it exists, there is a next page."""
    items = [dict(row._mapping) for row in rows[:limit]]
    return {"items": items, "next": items[-1][position] if len(rows) > limit else None}

# In list_movements:
        if after is not None:
            query = query.where(Movement.id < after)
        return page(session.execute(query.order_by(Movement.id.desc()).limit(limit + 1)).all(), limit, "id")
```

Then ask the service, with the quotes, because `&` has a meaning in both shells:

```bash
python tools/call.py GET "/products/LAMP-E27/movements?limit=2"
python tools/call.py GET "/products/LAMP-E27/movements?limit=2&after=5"
```

`GET /products` uses the same function, in the order of the codes. It is the list that Marina needs to decide what to buy. Set 60 cables aside and read it:

```bash
python tools/call.py POST /reservations sku=CABLE-10 warehouse=NORTH quantity=60 reference=ORDER-8
python tools/call.py GET /products
```

## Expected results

The first page, and then the second one by count and by position. Run on Linux with PostgreSQL 17 in Docker:

```text
id  change  reason
5   -20     sale
4   20      purchase
(2 rows)
id  change  reason
4   20      purchase
3   -3      correction
(2 rows)
id  change  reason
3   -3      correction
2   -12     sale
(2 rows)
```

By count, the purchase of 20 appears twice, and whoever adds up the pages gets a wrong total. The service answers the new sale and the movement 5 in its first page, with `"next":5`, and the movements 4 and 3 in the second.

The list for Marina, with the lines separated here to read better:

```text
200 {"items":[
{"sku":"CABLE-10","name":"Cable, 10 metres","quantity":65,"available":5},
{"sku":"LAMP-E27","name":"LED lamp E27","quantity":24,"available":24},
{"sku":"SWITCH-1","name":"Single switch","quantity":0,"available":0}],"next":null}
```

The shelf is full of cables, and only 5 can be sold. The switch appears with 0, because a product that ended is the one that must be bought. This list replaces the charts that you left out in M01.

## Common errors

Using the date as the position: the two movements of a transfer have the same one, so a page that ends between them loses the second. A list without a limit "because there are few products": it works until the day it does not. Answering an unknown product with an empty list: the client believes that the product exists and never moved.

## Safety

`limit` stops at 100 because the client chooses it. Without a maximum, one request could ask for the whole history and keep the database busy. The value of `after` also comes from outside, so it goes as a parameter, like all the others.

## Guided activity

1. After a new start, the lamp has 5 movements. Without running, write how many requests a client needs to read them all with `limit` 2, with 5 and with 6. Which of them would change if the service did not read the extra row?
2. Copy `tests/test_catalog.py` from the milestone. In both lists of `catalog.py`, change `limit + 1` to `limit`, run the file, explain what a client loses, and undo it.
3. Send the list above to Marina in two sentences: what to buy first, and what the list does not say.
4. Close the milestone. Change the version in `app/__init__.py` to `0.3.0`, bring the examples of R4, R5 and Q2 and the lists to `docs/acceptance.md` and `docs/api.md`, restart the service, and run:

```bash
python -m pytest -q
python ../backend-capstone-study-guide/practice/check.py 0.3
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.3/app app
```

From this milestone on, the checker also records data in your database: the warehouses `CHECK-A` and `CHECK-B`, and one product `CHECK-...` each time.

Compare with the [answer](../answers/README.md#lists-and-reports). For more about this technique, see [keyset pagination](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m09/keyset-pagination/README.md).

## Summary

Continue from a position and not from a count, read one row more to know if there is a next page, and always set a maximum. Your Stockhouse is now at milestone 0.3: everything that Marina asked about the stock works, and M05 decides who may do it.

## Navigation

[Guide](../../../README.md) · [Previous: Safe Retries](../safe-retries/README.md)
