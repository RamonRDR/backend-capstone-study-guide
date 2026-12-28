# Database Patterns

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Rules and queries in PostgreSQL that keep the stock right and answer real questions.

## CHECK

Refuses a row that breaks a simple rule, whoever writes it: the service, a script or a person.

**Syntax**

```sql
CONSTRAINT name CHECK (condition)
```

**Example**

```text
CHECK (quantity >= 0)

UPDATE balances SET quantity = -1
error: new row for relation "balances" violates check constraint "balances_never_negative"
```

**Caution:** A `CHECK` accepts `NULL`, so add `NOT NULL` too. It also sees only one row: it cannot add up the reservations.

**Learn:** [Rules in the Database](../../modules/m03/rules-in-the-database/README.md) · [Documentation](https://www.postgresql.org/docs/17/ddl-constraints.html#DDL-CONSTRAINTS-CHECK-CONSTRAINTS)

## UNIQUE

Stops two rows with the same value, also when two requests arrive together.

**Syntax**

```sql
CONSTRAINT name UNIQUE (column)
```

**Example**

```text
INSERT INTO warehouses (code, name) VALUES ('NORTH', 'x')
error: duplicate key value violates unique constraint "warehouses_code_unique"
DETAIL:  Key (code)=(NORTH) already exists.
```

**Caution:** Asking with a `SELECT` first does not replace it. Two requests can both read "it does not exist".

**Learn:** [From Domain to Tables](../../modules/m03/from-domain-to-tables/README.md) · [Documentation](https://www.postgresql.org/docs/17/ddl-constraints.html#DDL-CONSTRAINTS-UNIQUE-CONSTRAINTS)

## FOREIGN KEY

Makes a row point to another one that exists. A balance cannot belong to an unknown product.

**Syntax**

```sql
CONSTRAINT name FOREIGN KEY (column) REFERENCES other_table (id)
```

**Example**

```text
UPDATE balances SET product_id = 99 WHERE product_id = 1
error: insert or update on table "balances" violates foreign key constraint "balances_product_id_fk"
DETAIL:  Key (product_id)=(99) is not present in table "products".
```

**Caution:** PostgreSQL does not create an index on the column that points. Create one only when a real question needs it.

**Learn:** [Rules in the Database](../../modules/m03/rules-in-the-database/README.md) · [Documentation](https://www.postgresql.org/docs/17/ddl-constraints.html#DDL-CONSTRAINTS-FK)

## GENERATED ALWAYS AS IDENTITY

Lets the database number the rows, and refuses a number chosen by hand.

**Syntax**

```sql
id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY
```

**Example**

```text
INSERT INTO products (id, sku, name) VALUES (9, 'X-1', 'x')
error: cannot insert a non-DEFAULT value into column "id"
DETAIL:  Column "id" is an identity column defined as GENERATED ALWAYS.
```

**Caution:** The numbers have gaps, because an undone insert also uses one. Never use them to count rows.

**Learn:** [From Domain to Tables](../../modules/m03/from-domain-to-tables/README.md) · [Documentation](https://www.postgresql.org/docs/17/ddl-identity-columns.html)

## Period with two edges

Selects a month without losing its last night: the start is included, and the start of the next month is not.

**Syntax**

```sql
WHERE moment >= 'START' AND moment < 'START OF THE NEXT PERIOD'
```

**Example**

```sql
-- queries/what-was-sold.sql, shortened
WHERE m.reason = 'sale'
  AND m.created_at >= '2026-11-01T00:00:00Z' AND m.created_at < '2026-12-01T00:00:00Z'
```

**Caution:** The `Z` means UTC, and the November of the shop may start some hours before or after. Ask which clock counts.

**Learn:** [Queries for Real Questions](../../modules/m03/queries-for-real-questions/README.md) · [Documentation](https://www.postgresql.org/docs/17/datatype-datetime.html#DATATYPE-TIMEZONES)

## LEFT JOIN with coalesce

Keeps the line of a product or a warehouse that has nothing yet, and shows 0 in place of an empty value.

**Syntax**

```sql
SELECT coalesce(b.column, 0) FROM a LEFT JOIN b ON b.a_id = a.id
```

**Example**

```sql
-- queries/where-is-everything.sql
SELECT p.sku, w.code AS warehouse, coalesce(b.quantity, 0) AS quantity
FROM products AS p
CROSS JOIN warehouses AS w
LEFT JOIN balances AS b ON b.product_id = p.id AND b.warehouse_id = w.id
ORDER BY p.sku, w.code;
```

**Caution:** A condition about the right table belongs in `ON`. In `WHERE`, it removes the empty lines that you wanted to keep.

**Learn:** [Queries for Real Questions](../../modules/m03/queries-for-real-questions/README.md) · [Documentation](https://www.postgresql.org/docs/17/queries-table-expressions.html#QUERIES-JOIN)

## IS DISTINCT FROM

Compares two values also when one of them is `NULL`. The check between balance and history depends on it.

**Syntax**

```sql
WHERE a IS DISTINCT FROM b
```

**Example**

```text
-- the end of queries/disagreements.sql: WHERE b.quantity IS DISTINCT FROM h.total
python tools/sql.py queries/disagreements.sql
product_id  warehouse_id  balance  history
(0 rows)
```

**Caution:** With `<>`, a balance without history gives `NULL`, and the worst case disappears from the result.

**Learn:** [Balance and History](../../modules/m03/balance-and-history/README.md) · [Documentation](https://www.postgresql.org/docs/17/functions-comparison.html)

## sum() OVER

Adds up the rows until each one, so that the history shows the balance after each movement.

**Syntax**

```sql
sum(column) OVER (ORDER BY id)
```

**Example**

```text
-- queries/what-happened.sql
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
```

**Caution:** Order by something unique, such as `id`. Rows with the same moment would all show the same total.

**Learn:** [Queries for Real Questions](../../modules/m03/queries-for-real-questions/README.md) · [Documentation](https://www.postgresql.org/docs/17/tutorial-window.html)

## Index for one question

Makes one frequent query read few rows. Put the column that is compared with `=` first, and then the one that gives the order.

**Syntax**

```sql
CREATE INDEX name ON table_name (filter_column, order_column)
```

**Example**

```python
# migrations/versions/0002_movements_by_product.py: the history of one product, the newest first
op.create_index("movements_by_product", "movements", ["product_id", "id"])
```

**Caution:** Every index makes each insert a little slower. One that no plan uses is only a cost.

**Learn:** [Indexes with Evidence](../../modules/m03/indexes-with-evidence/README.md) · [Documentation](https://www.postgresql.org/docs/17/indexes-multicolumn.html)

## EXPLAIN (ANALYZE, BUFFERS)

Runs a query and shows the plan, the time and the blocks that were read. It is the evidence for or against an index.

**Syntax**

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT ...
```

**Example**

```text
EXPLAIN (ANALYZE, BUFFERS) SELECT id FROM movements WHERE product_id = 1 ORDER BY id DESC LIMIT 51
(shortened, with 12 movements in the table)
->  Bitmap Index Scan on movements_by_product (actual time=0.233..0.233 rows=8 loops=1)
      Index Cond: (product_id = 1)
Execution Time: 0.327 ms
```

**Caution:** `ANALYZE` really runs an `UPDATE` or a `DELETE`. And a plan with ten rows says nothing about a large table: measure with many invented rows.

**Learn:** [Indexes with Evidence](../../modules/m03/indexes-with-evidence/README.md) · [Documentation](https://www.postgresql.org/docs/17/using-explain.html#USING-EXPLAIN-ANALYZE)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Errors and Status Codes](../errors-and-status-codes/README.md) · [Next: Migration Steps](../migration-steps/README.md)
