# Balance and History

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Keep a history that explains the balance and prove that the two agree

## Prerequisites

[Rules in the Database](../rules-in-the-database/README.md), with the lab terminal open and decision 0002, from M02, in `docs/decisions/`.

## Concepts

In M02 you decided to keep both the balance and its history. The price of that decision was known: two places can disagree. No constraint prevents it, because the rule crosses many rows. What you can do is find every disagreement with one query, and run it whenever you want.

The query has two details that are easy to get wrong:

- `FULL JOIN` keeps the rows of both sides. A balance without any movement appears, and so does a history without a balance.
- `IS DISTINCT FROM` compares even when one side is `NULL`. With `<>`, the result of that comparison is unknown, and the worst cases disappear from the answer.

When the two disagree, do not simply make the numbers equal. First count the shelf, because the shelf says which side is wrong. If the history is missing something, add a movement with the reason `correction`. If the balance is wrong, set it to the sum of the history. The old movements stay as they are in both cases.

## Examples

Create the folder `queries` and, in it, the file `disagreements.sql`:

```sql
-- Does the history explain every balance? A correct database returns no line.
SELECT product_id, warehouse_id, b.quantity AS balance, h.total AS history
FROM balances AS b
FULL JOIN (
    SELECT product_id, warehouse_id, sum(change) AS total
    FROM movements
    GROUP BY product_id, warehouse_id
) AS h USING (product_id, warehouse_id)
WHERE b.quantity IS DISTINCT FROM h.total
ORDER BY product_id, warehouse_id;
```

In the lab terminal, remove the leftovers of the last lesson and record a short history of lamps in North, first without the balance:

```bash
python tools/sql.py "DELETE FROM movements; DELETE FROM balances"
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 40, 'purchase'), (1, 1, -12, 'sale'), (1, 1, -3, 'correction')"
python tools/sql.py queries/disagreements.sql
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 1, 25)"
python tools/sql.py queries/disagreements.sql
```

Now someone finds one more lamp on the shelf and edits the balance directly. Find it, and repair it with a correction:

```bash
python tools/sql.py "UPDATE balances SET quantity = 26 WHERE product_id = 1 AND warehouse_id = 1"
python tools/sql.py queries/disagreements.sql
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 1, 'correction')"
python tools/sql.py queries/disagreements.sql
```

## Expected results

The four answers of the query, in order. In the first one, the balance does not exist yet:

```text
product_id  warehouse_id  balance  history
1           1                      25
(1 rows)

product_id  warehouse_id  balance  history
(0 rows)

product_id  warehouse_id  balance  history
1           1             26       25
(1 rows)

product_id  warehouse_id  balance  history
(0 rows)
```

The shelf has 26, and now the history says why. The three old movements did not change. This was run on Linux with PostgreSQL 17 in Docker.

## Common errors

Editing or deleting an old movement so that the sum fits: the report of last month changes in silence. Repairing the balance automatically every night: the numbers look right, and the defect that breaks them stays alive. Reading an empty answer as "the stock is right": it only says that the two records agree.

## Safety

`DELETE` without `WHERE` empties the table. Here it runs in `lab`, with invented rows. Look at which terminal you are in before each command that deletes: `python tools/sql.py "SHOW search_path"` answers `lab` in the right one.

## Guided activity

Continue in the lab, where both sides say 26. For each situation, in this order, predict the answer of `disagreements.sql`, and then write and run the repair:

1. A script recorded a sale of 6 lamps in `movements` and stopped before it changed the balance. The shelf has 20. Insert the movement of -6 to create the situation.
2. After that repair, someone counts the shelf and finds 19: one lamp broke, and nobody recorded it.
3. Send a sale of 30 with its movement and its balance in one command, as below. What is in each table afterwards?

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -30, 'sale'); UPDATE balances SET quantity = quantity - 30 WHERE product_id = 1 AND warehouse_id = 1"
```

Compare with the [answer](../answers/README.md#balance-and-history).

## Summary

The history explains the balance, and one query proves that they agree. Count first, repair the side that is wrong, and never rewrite the past.

## Navigation

[Guide](../../../README.md) · [Previous: Rules in the Database](../rules-in-the-database/README.md) · [Next: The First Migration](../first-migration/README.md)
