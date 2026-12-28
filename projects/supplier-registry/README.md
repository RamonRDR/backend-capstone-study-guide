# Supplier Registry

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Add suppliers to Stockhouse, from the table to the tested route.

**Level:** Junior · **Time:** 4-6 hours · **Before:** [Limiting What Comes In](../../modules/m05/limiting-input/README.md), [Testing with PostgreSQL](../../modules/m06/testing-with-postgresql/README.md)

## Context

Marina writes: "The contacts of our suppliers are in three notebooks and one phone. When the lamps end, I lose half an hour looking for the e-mail of the factory. I want one list: a short code, the name and the e-mail for orders. The sellers may look at it, but only managers change it. One more thing: the factory in the north and the one in the south are two suppliers with the same e-mail."

You take this from the table to the tested route, alone. Stockhouse already does something similar with products and warehouses. Part of the work is to find what you can reuse, and to notice where a supplier is different.

## Requirements

1. A migration after `0004` creates the table `suppliers`, with `id`, `code`, `name` and `email`. The class `Supplier` in `app/models.py` describes it. No column may be empty, and `downgrade` removes the table.

2. The `code` follows the rule of a warehouse: capital letters, numbers and single hyphens, up to 20 characters. It never repeats. The database itself refuses a repeated code and a code in another format, also when someone types SQL.

3. The `email` has one `@` with something on each side, no spaces, and up to 254 characters. The `name` follows the rule of the other names. An unknown field is refused.

4. `POST /suppliers` receives `code`, `name` and `email`, and answers 201 with the same three fields. Only a manager may use it. A repeated code receives 409, `/problems/already-exists`, and changes nothing, also when two equal requests arrive together.

5. `GET /suppliers/{code}` answers one supplier, or 404. `GET /suppliers` answers `items` and `next` in the order of the codes, with `after` and `limit` as in `GET /products`. Everyone who is logged in may read.

6. Your tests are in `tests/test_suppliers.py`. They notice when the next page never comes, when a seller may add, and when an unknown field is ignored.

7. Nothing that 1.0 promised breaks. Update `contract.json` with `python tools/contract.py save` and the number of closed operations in `tests/test_access.py`, and leave the whole suite passing.

## Start

In a terminal with the environment and the two variables of your Stockhouse, from the folder of the guide:

```bash
python practice/exercise.py start m09/supplier-registry ../supplier-registry
cd ../supplier-registry
git init
git add -A
git commit -m "chore: start the project"
```

To try it by hand, give the project a schema of its own, as you did with `lab` in [Rules in the Database](../../modules/m03/rules-in-the-database/README.md), so that its migrations never reach the data of your `my-stockhouse`. In Bash:

```bash
python tools/sql.py "CREATE SCHEMA suppliers"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dsuppliers"
python -m alembic upgrade head
python -m app.seed
```

In PowerShell, the second line is `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dsuppliers"`. Copy `call.py` from your `my-stockhouse` to send requests. When you want to check your work, go back to the folder of the guide:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/supplier-registry ../supplier-registry
```

The first test already exists, in [tests/test_suppliers.py](../../practice/m09/supplier-registry/start/tests/test_suppliers.py), and most of the others are missing on purpose. A good first slice is the smallest path that a manager can use: the table, one function, one route and that test. Then add one requirement at a time.

## What the checker sees

It runs fixed tests in a copy of your folder: the routes, the refusals with the name of the wrong field, the pages, the table, the migration down and up, and two equal requests whose order the test decides. Then it runs `tests/test_suppliers.py`, and plants three defects in shared code to see whether your tests notice. It looks for the text of `page` in `app/catalog.py`, `check_manager` in `app/rules.py` and `Body` in `app/schemas.py`, so use these three and leave them as they are.

It does not see whether you copied a rule in place of reusing it, whether the names of your tests explain anything, or whether `docs/api.md` still tells the truth. The rubric is for that. Open the [solution](solution/README.md) only after you have used it.

## Rubric

| Point | 0: missing | 1: with holes | 2: solid |
|---|---|---|---|
| Reuse | The rule of the code is written again in several places | The shape is reused, and the paging is a copy | `Code`, `Name` and `page` are used, and only the e-mail is new |
| Protection of the data | Only the API checks | The database checks, and a simultaneous repetition answers 500 | The database decides, and the code turns its refusal into 409 |
| Tests | Only the happy path | Refusals too, and one checks several rules at once | Each name says a rule, and you saw each test fail once |
| Delivery | One commit with everything | Small commits, and documents of 1.0 | Commits by slice, and `docs/api.md`, `docs/roles.md` and `docs/domain.md` updated |

## Extensions

1. A supplier changes its e-mail. Which operation do you add, who may use it, and what do you lose if you only overwrite the value?
2. Marina wants to know which supplier sells each product. One product may have two suppliers. Draw the tables before you write anything.
3. Someone types `Orders@BrightCo.example` and later `orders@brightco.example`. Is it the same address? Decide what to save.

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Next: Low Stock Report](../low-stock-report/README.md)
