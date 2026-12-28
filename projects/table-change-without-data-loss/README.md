# Table Change without Data Loss

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Split a column in use into a new table without losing data or stopping the previous version.

**Level:** Mid-level · **Time:** 6-9 hours · **Before:** [Testing Migrations](../../modules/m06/testing-migrations/README.md), [Going Back a Version](../../modules/m07/going-back/README.md)

## Context

Marina wants to write the day on which a customer promised to come. That day belongs to the order, and Stockhouse has no orders. It has a text, `reservations.reference`, that each person types in their own way: `ORDER-7`, `" order-7 "`, `Order-7`. Before the day can exist, the order needs a place of its own.

The shop does not stop for this. Version 1.0 keeps selling while you change the table under it, and for some days both versions may run. In [Changing a Table in Use](../../modules/m03/changing-a-table-in-use/README.md) you gave a column a new name, with a version in the middle that wrote both. This time there is no version in the middle: 1.0 cannot be changed, and your new version does not know the old column. The one who understands both sides has to be the database.

## Requirements

1. Two texts are the same order when they are equal without the spaces around them and in capital letters. A text with nothing left belongs to the order `NO-NUMBER`. Any other text is kept, also when it is not a number.

2. Migration `0005` creates `orders`, with `id` and a unique `number`, and adds `reservations.order_id`, which may still be empty. Every old reservation receives its order. Nothing that version 1.0 reads changes, not even a space.

3. After `0005`, version 1.0 still inserts, reads and closes reservations with its own SQL. The new version sees the right order in what 1.0 writes, and 1.0 finds the number in `reference` in what the new version writes.

4. In the API, nothing changes for the clients. The field is still called `reference`, and the new version answers with the number of the order.

5. Both versions may use the same new order at the same moment. It exists once, and nobody receives an error.

6. Migration `0006` removes `reservations.reference` and makes `order_id` required. If any reservation has no order, or has an order that is not the one of its text, it refuses, says how many there are, and leaves everything as it was. The same code of the new version works before and after it.

7. Each step goes back. From `0006` to `0005`, version 1.0 works again, with the number of the order in `reference`. From `0005` to `0004`, each text is as it was typed.

8. In `docs/delivery.md`, write the plan in order: which command, which version is running, what proves that you may continue, and until when it is possible to go back.

## Start

In a terminal with the environment and the two variables of your Stockhouse, from the folder of the guide:

```bash
python practice/exercise.py start m09/table-change-without-data-loss ../table-change-without-data-loss
cd ../table-change-without-data-loss
git init
git add -A
git commit -m "chore: start the project"
```

To try it by hand, give the project a schema of its own, as you did with `lab` in [Rules in the Database](../../modules/m03/rules-in-the-database/README.md), so that its migrations never reach the data of your `my-stockhouse`. In Bash:

```bash
python tools/sql.py "CREATE SCHEMA orders"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dorders"
python -m alembic upgrade 0004
python -m app.seed
```

In PowerShell, the second line is `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dorders"`. Copy `call.py` from your `my-stockhouse` to send requests. When you want to check your work, go back to the folder of the guide:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/table-change-without-data-loss ../table-change-without-data-loss
```

The folder has seven invented reservations, typed as people type, in [strange-reservations.sql](../../practice/m09/table-change-without-data-loss/start/strange-reservations.sql). Load them before you write the first migration, and predict which orders must exist:

```bash
python tools/sql.py strange-reservations.sql
```

To let the database translate, read about [triggers in PL/pgSQL](https://www.postgresql.org/docs/17/plpgsql-trigger.html). You need only a small one, `BEFORE INSERT`, that fills in the column that is empty.

## What the checker sees

It starts from `0004` with the seven reservations, climbs one step at a time, and between the steps plays version 1.0 with the same SQL that 1.0 sends. It damages two links and expects the last step to refuse. It goes back from each step. Then it runs the tests of the stock and of the migrations.

It does not see your plan, how long the table is closed with your real number of rows, or whether `0006` can run by accident on the first day. The last one is the most expensive mistake of this project. Think about it before you open the [solution](solution/README.md).

## Rubric

| Point | 0: missing | 1: with holes | 2: solid |
|---|---|---|---|
| Two versions | The shop stops for the change | 1.0 writes, and the new version sees it later | Each version sees at once what the other writes |
| Strange data | Discovered during the delivery | Cleaned by a rule that nobody wrote down | Counted before, with a rule that Marina accepted |
| Removal | It trusts the copy | It looks for empty links | It compares each link with the text, with the table closed |
| Plan | "Run the migrations" | Steps in order, without a proof between them | Each step has its proof, its way back and what is lost |

## Extensions

1. The table has 80 million rows, and one `UPDATE` would close it for a long time. How do you change `0005`?
2. Now add the day that Marina asked for. Which operation receives it, and what happens with `NO-NUMBER`?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Repeatable CSV Import](../repeatable-csv-import/README.md) · [Next: Inherited Service Rescue](../inherited-service-rescue/README.md)
