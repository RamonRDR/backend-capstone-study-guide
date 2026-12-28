# M03: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## From Domain to Tables

1. Nothing in the design. One row enters `warehouses`, and balances for it appear when products arrive.
2. One row, in `products`. With `sku` as the key, the 300 movements and the balances keep a copy of the wrong text, and all of them must change together. The domain says that a `sku` never changes, and that is still the rule for the clients of the API: this is the correction of a typing mistake, not a new name.
3. Two rows for lamps in North, one with 25 and another with 3. Each seller may read a different one. If you want the `id` anyway, the pair still needs to be unique, and then the `id` adds nothing.
4. Two movements of the same product at the same moment collide, and a correct sale is refused. It can happen even with one user: in PostgreSQL, `now()` returns the start of the transaction, so a transfer that records two movements gives both the same time.

[Back to the lesson](../from-domain-to-tables/README.md)

## Rules in the Database

1. The first two are refused, and the last two are accepted:

```text
error: new row for relation "movements" violates check constraint "movements_change_something"
error: new row for relation "movements" violates check constraint "movements_known_reason"
INSERT 0 1
INSERT 0 1
```

2. The empty name passes because, for PostgreSQL, an empty text is a value and not `NULL`. A `CHECK` could refuse it, but an ugly name does not break the count, so the check of the request can handle it, with a clear message. The milestone leaves it out of the database.

The purchase of minus five contradicts the domain, where a purchase enters. Before you add a `CHECK` that ties the sign to the reason, ask Marina what happens when a customer brings a product back, or when a purchase returns to the supplier. If you guess now, you may have to change the table later. The milestone leaves this rule to the code that records movements. Another decision is also good if you wrote the reason.

3. The available quantity needs the balance and the reservations, so it belongs to the code. `balances_never_negative` remains below it as the last protection. A transfer is two changes: a transaction in the code joins them, and no constraint of this design can see that one side is missing. The code of a warehouse belongs to the database, and it is already there: `warehouses_code_unique`.

[Back to the lesson](../rules-in-the-database/README.md)

## Balance and History

1. The query returns one line, with 26 and 20. The history is right and matches the shelf, so only the balance changes:

```sql
UPDATE balances SET quantity = 20 WHERE product_id = 1 AND warehouse_id = 1;
```

A new movement here would be a mistake: the sale is already recorded.

2. The query returns no line, because both records say 20 and both are wrong. Only counting finds this. The repair changes the two together, and the query stays empty:

```sql
INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -1, 'correction');
UPDATE balances SET quantity = quantity - 1 WHERE product_id = 1 AND warehouse_id = 1;
```

3. Nothing changes: the balance still says 19, and there are still 6 movements. The second statement breaks a rule, and the tool runs both in one transaction, so PostgreSQL also undoes the first one:

```text
error: new row for relation "balances" violates check constraint "balances_never_negative"
DETAIL:  Failing row contains (1, 1, -11).
```

This is how the situation of item 1 is prevented, and M04 builds the service on it.

[Back to the lesson](../balance-and-history/README.md)

## The First Migration

1. Alembic finds the column, and `/ready` would answer 503 with `database not migrated`, because the service would ask for a column that does not exist:

```text
FAILED: New upgrade operations detected: [('add_column', None, 'products', Column('barcode', String(length=40), table=<products>, nullable=False))]
```

2. It says `No new upgrade operations detected.`, and the protection is gone. You can see it by asking PostgreSQL for the list, which has three names in place of four, or by trying to break the rule: a balance of -5 enters.

```sql
SELECT conname FROM pg_constraint
WHERE contype = 'c' AND connamespace = 'lab'::regnamespace
ORDER BY conname;
```

```text
conname
movements_change_something
movements_known_reason
products_sku_format
(3 rows)
```

Alembic has an option that compares the names of `CHECK` constraints, but never what they say. A test that tries to break each rule is stronger, and the next lesson brings one.

3. One example of the page, shortened: "In 0.1, an empty database counted as ready. We could compare the number of the migration, create the tables at the start, or ask for the tables and columns that we use. We chose the last one. The first would stop an old version that still works, and the second hides a migration inside a start, where two copies could run it together. A type or a rule that changed is not noticed, so migrations also need tests." The complete page is in `stockhouse/0.2/docs/decisions`.

A good page has the problem that started it, at least two options that someone could really choose, the reason and one consequence that is not pleasant.

[Back to the lesson](../first-migration/README.md)

## Seed Data

1. Nothing. It answers `0 movements added.`, the balance stays at 20 and the name stays `Lamp`. The loader fills what is missing and respects what is there. If you ever need to correct names from the file, that is another command, with another name, because it overwrites the work of someone.

2. It adds 7 movements and changes no balance. The query returns two lines:

```text
product_id  warehouse_id  balance  history
1           1             20       45
2           1             65       130
(2 rows)
```

The place that is missing is lamps in South. Its history is 20 in and 20 out, which adds up to 0, and twice 0 is still 0. The movements are duplicated there and the query cannot see it, so the report of what was sold would show 20 lamps too many. A check that compares sums finds only the errors that change a sum.

3. `test_a_second_seed_adds_nothing`, because it counts the movements in place of adding them up:

```text
FAILED tests/test_database.py::test_a_second_seed_adds_nothing - assert 7 == 0
1 failed, 25 passed in 1.67s
```

[Back to the lesson](../seed-data/README.md)

## Queries for Real Questions

1. By hand: North bought 40 lamps and 100 cables, which is 140, and South bought 20 lamps. The query needs no balance, only movements:

```sql
SELECT w.code AS warehouse, sum(m.change) AS bought
FROM movements AS m
JOIN warehouses AS w ON w.id = m.warehouse_id
WHERE m.reason = 'purchase'
  AND m.created_at >= '2026-11-01T00:00:00Z' AND m.created_at < '2026-12-01T00:00:00Z'
GROUP BY w.code
ORDER BY w.code;
```

```text
warehouse  bought
NORTH      140
SOUTH      20
(2 rows)
```

A warehouse that bought nothing does not appear. If Marina needs to see it with 0, start from `warehouses` with a `LEFT JOIN`, and put the conditions of the movement in the `ON`.

2. The query of the milestone still shows only the 32 lamps, because 22:30 in the shop is 01:30 of December 1 in UTC. With the edges of the shop, the cables appear:

```sql
  AND m.created_at >= '2026-11-01T00:00:00-03:00' AND m.created_at < '2026-12-01T00:00:00-03:00'
```

```text
sku       sold
LAMP-E27  32
CABLE-10  5
(2 rows)
```

A fixed `-03:00` is only right where the clock never changes. Where it does, use the name of the zone, such as `'2026-11-01'::timestamp AT TIME ZONE 'America/New_York'`, and PostgreSQL finds the difference of each date.

3. For example: "If someone sells at half past ten at night on November 30, in which month should the report show it? In which city is the clock that we should follow?". The stored data does not change with the answer, only the edges of the report. Until she answers, the milestone uses UTC, and the file says so with the `Z`. A good question shows one concrete case, uses no technical word and has an answer that changes the query.

[Back to the lesson](../queries-for-real-questions/README.md)

## Indexes with Evidence

1. The plan did not change. It is a `Parallel Seq Scan` before and after, with the same number of blocks:

```text
->  Parallel Seq Scan on movements
      Filter: (warehouse_id = 1)
size
1368 kB
(1 rows)
```

With two warehouses, half of the table fits the condition, and reading everything in order is cheaper than jumping through an index. The decision is no: it would cost 1368 kB and a little time at each insert, and give nothing. Write also when to look again: with many warehouses, or with a query that asks for one warehouse and one short period.

2. It already exists. PostgreSQL creates an index for each `UNIQUE`, because it needs one to find repeated values. The plan in the lab proves it:

```bash
python tools/sql.py "EXPLAIN SELECT name FROM products WHERE sku = 'TEST-500'"
```

```text
Index Scan using products_sku_unique on products  (cost=0.28..8.29 rows=1 width=16)
```

3. No. The table has 7 rows in a single block, and reading that block is cheaper than reading the index first:

```text
Sort  (cost=1.15..1.16 rows=5 width=15)
  Sort Key: id
  ->  Seq Scan on movements  (cost=0.00..1.09 rows=5 width=15)
        Filter: (product_id = 1)
```

The index exists, and PostgreSQL chooses at each query. This is why the evidence came from the lab and not from the sample data.

[Back to the lesson](../indexes-with-evidence/README.md)

## Changing a Table in Use

1. The table as measured:

| After | A inserts | B inserts | C inserts |
|---|---|---|---|
| Expand | Yes | Yes | No: `name` is still required |
| Move | No: `label` is now required | Yes | Yes |
| Contract | No | No: `name` is gone | Yes |

Read it as a staircase: A and B, then B and C, then C. Version B is the bridge, and no step accepts A and C together.

2. The move step, in one transaction, and the contract step:

```sql
-- Move
UPDATE products SET label = name WHERE label IS NULL;
ALTER TABLE products ALTER COLUMN label SET NOT NULL;
ALTER TABLE products ALTER COLUMN name DROP NOT NULL;

-- Contract
ALTER TABLE products DROP COLUMN name;
```

If you forgot `DROP NOT NULL`, version C fails until the contract step, and you cannot run B and C side by side. If a row arrived after the `UPDATE`, PostgreSQL refuses the second line with `column "label" of relation "products" contains null values`. That refusal is useful: some A is still running.

3. No. It answers `ready`, because the column `name` is still there, but every insert of A fails. `/ready` proves that the columns can be read, not that the version can write. The order of the steps protects you, and `/ready` is only a second check. Testing a migration with data is a subject of M06.

4. All the tests pass, the checker finds nothing wrong, and the last command shows no difference, except for `__pycache__` folders:

```text
DROP SCHEMA
32 passed in 2.38s
Milestone 0.2, database running: 0 problem(s).
```

The same comparison with `app`, `queries`, `tools` and `tests` shows only what you changed on purpose, such as the spaces around the address from M00. If the comparison names a migration `0003`, you wrote it in the wrong folder: delete it there.

[Back to the lesson](../changing-a-table-in-use/README.md)
