# Indexes with Evidence

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Add an index only after a measured plan and say what it costs

## Prerequisites

[Queries for Real Questions](../queries-for-real-questions/README.md).

## Concepts

To find the movements of one product, PostgreSQL reads the whole table and throws away the rest. An index is a second, ordered copy of some columns, which says where each row is. It avoids that reading, and it is not free: it takes space, and every new movement must also be written in it.

So an index is a purchase, and a purchase needs a reason. Ask three things: which question of the service is slow, what the plan says before and after, and what we pay. The history of a product is a good candidate, because `GET /products/{sku}/movements` is in the contract and `movements` only grows.

Seven rows prove nothing. You need many invented rows, in the lab. `EXPLAIN (ANALYZE, BUFFERS)` runs the query and shows the plan. Look first at `Buffers`, the number of blocks of 8 kB that it touched, and at `Rows Removed by Filter`, the work thrown away. The time changes with the machine and with each run, while the blocks barely change.

## Examples

Save this as `many-movements.sql` in `my-stockhouse`. It is only for the measurement, so do not commit it:

```sql
-- Invented data for a measurement. Run it only in the schema lab.
INSERT INTO products (sku, name)
SELECT 'TEST-' || n, 'Test product ' || n FROM generate_series(1, 1000) AS n;

INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North'), ('SOUTH', 'South');

INSERT INTO movements (product_id, warehouse_id, change, reason, created_at)
SELECT 1 + n % 1000, 1 + n % 2, 1 + n % 9, 'purchase', '2026-01-01T00:00:00Z'::timestamptz + n * interval '1 minute'
FROM generate_series(1, 200000) AS n;

ANALYZE;
```

In the lab terminal, load it into empty tables and measure. The load took 7 seconds here:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"
python -m alembic upgrade head
python tools/sql.py many-movements.sql
python tools/sql.py "EXPLAIN (ANALYZE, BUFFERS) SELECT id, change, reason FROM movements WHERE product_id = 500 ORDER BY id"
python tools/sql.py "SELECT pg_size_pretty(pg_table_size('movements')) AS data, pg_size_pretty(pg_indexes_size('movements')) AS indexes"
```

The evidence is there, so describe the index in the model. Import `Index` from `sqlalchemy`, and add this line to `__table_args__` of `Movement`. The `id` comes second because the history is read in that order:

```python
        Index("movements_by_product", "product_id", "id"),
```

Write the migration by hand, in `migrations/versions/0002_movements_by_product.py`:

```python
"""index for the history of a product"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("movements_by_product", "movements", ["product_id", "id"])


def downgrade() -> None:
    op.drop_index("movements_by_product", table_name="movements")
```

Run `python -m alembic upgrade head` and `python -m alembic check` in the lab, and repeat the two measurements. For the cost of writing, insert 100000 rows with the index and without it. The `ROLLBACK` at the end undoes the rows and also the `DROP INDEX`:

```bash
python tools/sql.py "EXPLAIN (ANALYZE) INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT 1 + n % 1000, 1, 1, 'purchase' FROM generate_series(1, 100000) AS n; ROLLBACK"
python tools/sql.py "DROP INDEX movements_by_product; EXPLAIN (ANALYZE) INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT 1 + n % 1000, 1, 1, 'purchase' FROM generate_series(1, 100000) AS n; ROLLBACK"
```

## Expected results

The important lines of the plan before, shortened:

```text
Gather Merge  (... rows=200 loops=1)
  Buffers: shared hit=1704
  ->  Sort
        ->  Parallel Seq Scan on movements
              Filter: (product_id = 500)
              Rows Removed by Filter: 99900
Execution Time: 10.036 ms
```

And after:

```text
Sort  (... rows=200 loops=1)
  Buffers: shared hit=207
  ->  Bitmap Heap Scan on movements
        Heap Blocks: exact=200
        ->  Bitmap Index Scan on movements_by_product
              Index Cond: (product_id = 500)
Execution Time: 1.160 ms
```

| Measured here | Before | After |
|---|---:|---:|
| Blocks touched by the query | 1704 | 207 |
| Size of all the indexes of the table | 4408 kB | 8816 kB |
| Inserting 100000 rows | 2.28 s | 2.55 s |

The query touches eight times fewer blocks, and pays with 4408 kB and about 12% more time at each insert. The service reads the history often and records one movement at a time, so the purchase is worth it. This was run on Linux with PostgreSQL 17 in Docker. Your numbers will be different, and so may the shape of the plan.

## Common errors

Measuring once: the first run may read from the disk what the second finds in memory, so repeat it. An index "just in case" on each column: every movement pays for all of them. Creating it only in your database, by hand: the next machine does not have it. Forgetting `ANALYZE` after loading many rows: the planner decides with old statistics.

## Safety

`EXPLAIN ANALYZE` really runs the statement. With an `INSERT` or a `DELETE`, the change happens, unless a `ROLLBACK` follows. `CREATE INDEX` also makes the writes of that table wait until it ends. That is short here. In a large table in use, PostgreSQL has `CREATE INDEX CONCURRENTLY`, which is slower and cannot run inside a transaction.

## Guided activity

1. A colleague wants an index on `warehouse_id`, "because we filter by warehouse". In the lab, predict if this query will use it. Then create the index `trial`, measure before and after, write down its size, and decide.

```bash
python tools/sql.py "EXPLAIN (ANALYZE, BUFFERS) SELECT warehouse_id, sum(change) FROM movements WHERE warehouse_id = 1 GROUP BY warehouse_id"
python tools/sql.py "CREATE INDEX trial ON movements (warehouse_id); ANALYZE movements"
python tools/sql.py "SELECT pg_size_pretty(pg_relation_size('trial')) AS size"
python tools/sql.py "DROP INDEX trial"
```

2. Someone else asks for an index on `products.sku`, because each request looks for a product by its `sku`. What do you answer, and how do you prove it?
3. In the first terminal, run `python -m alembic upgrade head`, and then the `EXPLAIN` of the lesson with `product_id = 1`. Does PostgreSQL use the new index there? Why?

Compare with the [answer](../answers/README.md#indexes-with-evidence). To read plans better, see [execution plans](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m09/execution-plans/README.md).

## Summary

Name the question, measure with many rows, create the index in a migration, measure again and write the price. An index that no plan uses is only a cost.

## Navigation

[Guide](../../../README.md) · [Previous: Queries for Real Questions](../queries-for-real-questions/README.md) · [Next: Changing a Table in Use](../changing-a-table-in-use/README.md)
