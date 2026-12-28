# Low Stock Report

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Answer which products need to be bought, with a query and a report checked by hand.

**Level:** Junior · **Time:** 4-6 hours · **Before:** [Lists and Reports](../../modules/m04/lists-and-reports/README.md), [Testing with PostgreSQL](../../modules/m06/testing-with-postgresql/README.md)

## Context

Marina asked for charts, and in M01 she admitted that the question behind them is "what do I buy?". Now she is precise: "Every Monday I open the list of products and look for small numbers. But 5 lamps is a disaster, and 5 ladders is plenty. Let me say how many I want to keep of each product, and show me only the ones that are below, with how many are missing."

A colleague left a first query, [what-to-buy.sql](../../practice/m09/low-stock-report/start/queries/what-to-buy.sql), with defects on purpose. It runs without an error and gives wrong numbers. With a report, that is the most dangerous kind of defect: somebody buys with it. So this project starts on paper, and the code comes later.

## Requirements

1. Before any code, complete the last two columns by hand. The available units are the ones of both warehouses together, minus what is set aside and still open.

| Product | North | South | Reservations, open | Reservations, released | Minimum | Available | Missing |
|---|---:|---:|---|---|---:|---|---|
| `PLUG-3` | 4 | 3 | 2 | | 10 | | |
| `FUSE-16` | never | never | | | 6 | | |
| `TAPE-5` | 8 | never | 2 and 1 | 3 | 5 | | |
| `BULB-9` | 10 | never | 4 | | 0 | | |
| `CLAMP-2` | 5 | 5 | 1 and 2 | | 8 | | |

2. A product is in the report when its available units are **less** than its minimum. Equal is enough. "Never" means that no movement ever happened there, and such a product is also in the report when it has a minimum.

3. A migration after `0004` adds `products.minimum`, a whole number that is never negative. The products of today receive 0, which means "no warning", and version 1.0 can still add products after the migration.

4. `PUT /products/{sku}/minimum` receives `minimum`, from 0 to 1000000, and answers 200 with `sku` and `minimum`. Only a manager may use it. An unknown product receives 404.

5. `GET /reports/low-stock` answers `items` and `next`, with `after` and `limit` as in `GET /products`, in the order of the codes. Each item has `sku`, `name`, `available`, `minimum` and `missing`. Everyone who is logged in may read it.

6. Repair `queries/what-to-buy.sql`. It gives the same lines, with the columns `sku`, `available`, `minimum` and `missing`. `GET /products` does not change.

7. Your tests in `tests/test_low_stock.py` compare the route and the query with your table. The whole suite passes, after you update `contract.json` and the count in `tests/test_access.py`.

## Start

In a terminal with the environment and the two variables of your Stockhouse, from the folder of the guide:

```bash
python practice/exercise.py start m09/low-stock-report ../low-stock-report
cd ../low-stock-report
git init
git add -A
git commit -m "chore: start the project"
```

To try it by hand, give the project a schema of its own, as you did with `lab` in [Rules in the Database](../../modules/m03/rules-in-the-database/README.md), so that its migrations never reach the data of your `my-stockhouse`. In Bash:

```bash
python tools/sql.py "CREATE SCHEMA report"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dreport"
python -m alembic upgrade head
python -m app.seed
```

In PowerShell, the second line is `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dreport"`. Copy `call.py` from your `my-stockhouse` to send requests. When you want to check your work, go back to the folder of the guide:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/low-stock-report ../low-stock-report
```

Do requirement 1 first. Then write the migration, load the five products and run the query of the colleague. Before you repair it, explain each wrong number on paper.

## What the checker sees

It records the five products through your API and compares the report and the query with the right table. It checks the pages, who may change the minimum, the refused values, the old products and an insertion in the way of version 1.0. Then it runs `tests/test_low_stock.py` twice: with your work, and with the query of the colleague put back, which your tests must notice.

It does not see whether you filled in the table before the code, or whether the same sum is written in two places of `app/catalog.py`. It also cannot say whether Marina understands the word "missing". Use the rubric before you open the [solution](solution/README.md).

## Rubric

| Point | 0: missing | 1: with holes | 2: solid |
|---|---|---|---|
| Numbers by hand | They were copied from the output of the code | They were filled in, without the strange cases | Filled in before, and each wrong number of the colleague is explained |
| The query | It joins the three tables and adds up | It is right, and nobody knows why | Each table is added up alone, and a comment says why |
| One definition of "available" | Each place has its own | The report copies the one of the list | The list and the report use the same expression |
| Migration | Only for an empty database | Old products work, and 1.0 stops writing | Old products and the previous version work, and it was tried |

## Extensions

1. Marina wants the most urgent first. What is "urgent": the largest `missing`, or the largest part of the minimum? What happens to `after`?
2. The total is fine, and North has none, because all the units are in South. Is it a purchase? Which other report is hiding there?
3. Suggest a minimum from the sales of the last 30 days. What would make this number lie?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Supplier Registry](../supplier-registry/README.md) · [Next: Defect from an Issue](../defect-from-an-issue/README.md)
