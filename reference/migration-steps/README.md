# Migration Steps

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

How to change the tables with Alembic without losing data. Every command runs in the folder of the project.

## alembic revision --autogenerate

Compares the models with the database and writes a draft of the migration.

**Syntax**

```bash
python -m alembic revision --autogenerate --rev-id NUMBER -m "WHAT CHANGES"
```

**Example**

```python
# python -m alembic revision --autogenerate --rev-id 0005 -m "note of a reservation"
def upgrade() -> None:
    op.add_column('reservations', sa.Column('note', sa.String(length=80), nullable=True))
```

**Caution:** Read the draft before you run it. A renamed column appears as one removed and one added, which would delete the data.

**Learn:** [The First Migration](../../modules/m03/first-migration/README.md) · [Documentation](https://alembic.sqlalchemy.org/en/latest/autogenerate.html#what-does-autogenerate-detect-and-what-does-it-not-detect)

## alembic upgrade head

Runs, in order, every migration that the database does not have yet. Run it once, before the new version starts.

**Syntax**

```bash
python -m alembic upgrade head
```

**Example**

```text
python -m alembic upgrade head
python -m alembic current
0004 (head)
```

**Caution:** While it runs, the old version may still be working. The new tables must also serve the old code.

**Learn:** [When to Migrate](../../modules/m07/when-to-migrate/README.md) · [Documentation](https://alembic.sqlalchemy.org/en/latest/tutorial.html#running-our-first-migration)

## alembic check

Fails when the models describe something that no migration creates. The pipeline runs it after `upgrade head`.

**Syntax**

```bash
python -m alembic check
```

**Example**

```text
No new upgrade operations detected.

(with a new column in the models, shortened)
FAILED: New upgrade operations detected: [('add_column', None, 'reservations', Column('note', ...))]
```

**Caution:** It does not see everything. A changed condition in a `CHECK` passes, so test the rule with a wrong row too.

**Learn:** [Testing Migrations](../../modules/m06/testing-migrations/README.md) · [Documentation](https://alembic.sqlalchemy.org/en/latest/autogenerate.html#running-alembic-check-to-test-for-new-upgrade-operations)

## alembic current

Says in which migration the database is. `history` lists all of them, the newest first.

**Syntax**

```bash
python -m alembic current
python -m alembic history
```

**Example**

```text
0004 (head)

0003 -> 0004 (head), users, tokens and who did each change
0002 -> 0003, transfers, reservations and repeated requests
0001 -> 0002, index for the history of a product
<base> -> 0001, first tables
```

**Caution:** An empty answer means a database without migrations, or the address of another database. Check `STOCKHOUSE_DATABASE_URL`.

**Learn:** [The First Migration](../../modules/m03/first-migration/README.md) · [Documentation](https://alembic.sqlalchemy.org/en/latest/tutorial.html#getting-information)

## alembic downgrade

Undoes migrations until the one that you name. Use it in practice and in tests. In the shop, prefer the previous image or a new correction.

**Syntax**

```bash
python -m alembic downgrade REVISION
```

**Example**

```text
python -m alembic downgrade 0002
(with a transfer already recorded, shortened)
sqlalchemy.exc.IntegrityError: (psycopg.errors.CheckViolation) check constraint "movements_known_reason"
of relation "movements" is violated by some row
```

**Caution:** Going down deletes the columns and tables that the migration added, with their data. Here it stops and undoes everything, because the old rule has no place for a transfer.

**Learn:** [Going Back a Version](../../modules/m07/going-back/README.md) · [Documentation](https://alembic.sqlalchemy.org/en/latest/tutorial.html#downgrading)

## alembic --sql

Prints the SQL of a migration without connecting to the database, so that someone can read it before it runs.

**Syntax**

```bash
python -m alembic upgrade FROM:TO --sql
python -m alembic downgrade FROM:TO --sql
```

**Example**

```sql
-- python -m alembic downgrade 0002:0001 --sql, shortened
DROP INDEX movements_by_product;

UPDATE alembic_version SET version_num='0001' WHERE alembic_version.version_num = '0002';
```

**Caution:** It does not know where your database is. Without a start, an `upgrade` prints everything from the first migration.

**Learn:** [Changing a Table in Use](../../modules/m03/changing-a-table-in-use/README.md) · [Documentation](https://alembic.sqlalchemy.org/en/latest/offline.html)

## Expand, copy, contract

Renames or replaces a column while two versions of the service use the table. Each step accepts the version before it.

**Syntax**

```text
1. Expand:   add the new column, empty
2. Deploy the version that writes both columns
3. Copy:     fill the old rows, when the first version is gone
4. Deploy the version that uses only the new column
5. Contract: remove the old column, in a later version
```

**Example**

```python
# products.name becomes products.label, first step
op.add_column("products", sa.Column("label", sa.String(200), nullable=True))
```

**Caution:** The last step closes the way back. Do it only when nobody runs a version that needs the old column.

**Learn:** [Changing a Table in Use](../../modules/m03/changing-a-table-in-use/README.md) · [Documentation](https://alembic.sqlalchemy.org/en/latest/ops.html#alembic.operations.Operations.add_column)

## Named constraint

Gives each rule of a table a name that a later migration can remove and that an error message can show.

**Syntax**

```python
op.create_check_constraint(op.f("TABLE_NAME"), "TABLE", "CONDITION")
```

**Example**

```python
# migrations/versions/0003_transfers_and_reservations.py
REASONS = "movements_known_reason"
op.drop_constraint(op.f(REASONS), "movements", type_="check")
op.create_check_constraint(op.f(REASONS), "movements", "reason IN ('purchase', 'sale', 'correction', 'transfer')")
```

**Caution:** Without `op.f`, the naming convention may add the name of the table again, and the constraint is not found.

**Learn:** [Rules in the Database](../../modules/m03/rules-in-the-database/README.md) · [Documentation](https://alembic.sqlalchemy.org/en/latest/naming.html)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Database Patterns](../database-patterns/README.md) · [Next: Transactions and Concurrency](../transactions-and-concurrency/README.md)
