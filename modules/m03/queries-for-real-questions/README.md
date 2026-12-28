# Queries for Real Questions

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Answer the questions of the client with one query each and check the result by hand

## Prerequisites

[Seed Data](../seed-data/README.md), with the sample data loaded in the first terminal and the `continue` back in place.

## Concepts

Marina does not ask for tables. She asks "where is everything?", "why does North have 25 lamps?" and "what did we sell in November?". Each question becomes one query in one file, named after the question. If a question needs three queries and a spreadsheet, the design of the tables is probably wrong, and now is the cheap moment to find out.

A query that runs is not a query that is right. Before you write it, count the answer by hand from the seven movements of `app/seed.py`. Then the query has something to be compared with. Include what is easy to lose: a product that never entered, a balance that reached zero.

Months hide a trap. `timestamptz` stores a moment, not a date on a wall calendar. The last evening of November in the shop may already be December in UTC. So a month is a start and an end, and both need a time zone. Write the end as "before the first of December". Then no last second is lost, and the query does not depend on how many days the month has.

## Examples

Start with the tests, which hold the answers counted by hand. Three of them fail, because the files do not exist:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/test_queries.py tests/test_queries.py
python -m pytest -q tests/test_queries.py
```

Create `queries/where-is-everything.sql`. It begins with every possible pair, so that nothing disappears:

```sql
-- How many units of each product are in each warehouse? A product with none still appears.
SELECT p.sku, w.code AS warehouse, coalesce(b.quantity, 0) AS quantity
FROM products AS p
CROSS JOIN warehouses AS w
LEFT JOIN balances AS b ON b.product_id = p.id AND b.warehouse_id = w.id
ORDER BY p.sku, w.code;
```

Then `queries/what-happened.sql`, where a window function adds up the changes until each line:

```sql
-- Why does North have this number of lamps? One line per movement, with the balance after it.
SELECT to_char(m.created_at AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS day, m.reason, m.change,
       sum(m.change) OVER (ORDER BY m.id) AS balance
FROM movements AS m
JOIN products AS p ON p.id = m.product_id
JOIN warehouses AS w ON w.id = m.warehouse_id
WHERE p.sku = 'LAMP-E27' AND w.code = 'NORTH'
ORDER BY m.id;
```

And `queries/what-was-sold.sql`, with the two edges of the month:

```sql
-- How many units of each product were sold in November 2026?
SELECT p.sku, -sum(m.change) AS sold
FROM movements AS m
JOIN products AS p ON p.id = m.product_id
WHERE m.reason = 'sale'
  AND m.created_at >= '2026-11-01T00:00:00Z' AND m.created_at < '2026-12-01T00:00:00Z'
GROUP BY p.sku
ORDER BY sold DESC, p.sku;
```

```bash
python tools/sql.py queries/where-is-everything.sql
python tools/sql.py queries/what-happened.sql
python tools/sql.py queries/what-was-sold.sql
python -m pytest -q
```

## Expected results

Run on Linux with PostgreSQL 17 in Docker:

```text
sku       warehouse  quantity
CABLE-10  NORTH      65
CABLE-10  SOUTH      0
LAMP-E27  NORTH      25
LAMP-E27  SOUTH      0
SWITCH-1  NORTH      0
SWITCH-1  SOUTH      0
(6 rows)
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
(3 rows)
sku       sold
LAMP-E27  32
(1 rows)
```

By hand: 12 lamps left North and 20 left South, which is 32. The 35 cables were sold on December 2, so they stay out. All the tests pass: `32 passed` in total.

## Common errors

Joining `products` with `balances` and also with `movements`, and then adding up `quantity`: each balance is repeated once for each movement, and the 25 lamps become 125. Using `BETWEEN` with the last day of the month: that day ends at its first second. Changing the expected number of a test until it passes: count again by hand first.

## Safety

These files only read. If a question seems to need an `UPDATE`, it is not a question. The values are fixed inside the files because nobody else fills them in. When a value comes from a request, in M04, it goes as a parameter and never inside the text of the SQL.

## Guided activity

1. Marina asks: "how many units did each warehouse buy in November?". Count the answer by hand from `app/seed.py` and write it down. Then write `bought.sql` outside `queries`, run it and compare.
2. In the lab terminal, start the schema again, migrate and load the sample data. Then record a sale of 5 cables in the last evening of November, in a shop three hours behind UTC:

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason, created_at) SELECT product_id, warehouse_id, -5, 'sale', '2026-11-30T22:30:00-03:00' FROM balances WHERE quantity = 65; UPDATE balances SET quantity = 60 WHERE quantity = 65"
```

Predict what `what-was-sold.sql` says now, and check. Then change a copy of the query so that November is the November of that shop.

3. Which November is right? Write the question that you would send to Marina, without the words UTC and time zone.

Compare with the [answer](../answers/README.md#queries-for-real-questions).

## Summary

One question, one query, one answer counted by hand before. Keep the zeros in sight, and give every month a start, an end and a time zone.

## Navigation

[Guide](../../../README.md) · [Previous: Seed Data](../seed-data/README.md) · [Next: Indexes with Evidence](../indexes-with-evidence/README.md)
