# The First Migration

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Create the PostgreSQL schema with a migration and check it against the models

## Prerequisites

[Balance and History](../balance-and-history/README.md). Go back to your first terminal, the one without `lab` in the address.

## Concepts

In the lab you created the tables with `create_all`, and threw them away to add a rule. With real data you cannot throw them away. A migration is a small file that takes the database from one state to the next, and also says how to go back. The files stay in the repository in order, so every database can reach the same state.

Alembic writes the number of the last applied migration in a table of its own, `alembic_version`, and uses three files:

- `alembic.ini` says where the migrations are. It has no address and no password.
- `migrations/env.py` connects, with the same variable as the service, and shows the models to Alembic.
- `migrations/script.py.mako` is the form that each new migration fills in.

Now `/ready` also needs a new meaning. In 0.1 it asked only whether PostgreSQL answers, and a database without tables answers too. In 0.2 the service asks for every table and column that it uses, without reading any row. It does not compare the number of the migration: a newer database that still has everything would be refused for no reason. The migration runs as a separate step, never inside the start of the service.

## Examples

Bring the three files, read them and let Alembic compare the models with the empty database:

```bash
mkdir migrations
mkdir migrations/versions
cp ../backend-capstone-study-guide/stockhouse/0.2/alembic.ini alembic.ini
cp ../backend-capstone-study-guide/stockhouse/0.2/migrations/env.py migrations/env.py
cp ../backend-capstone-study-guide/stockhouse/0.2/migrations/script.py.mako migrations/script.py.mako
python -m alembic revision --autogenerate --rev-id 0001 -m "first tables"
```

Read the new `migrations/versions/0001_first_tables.py`: it is a draft, and you answer for it. Compare it with the one of the milestone, which creates the same tables in a tidier format, and keep the tidy one:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.2/migrations/versions/0001_first_tables.py migrations/versions/0001_first_tables.py
```

Before you apply it, repair `/ready`. In `app/database.py`, import `select` in place of `text`, `ProgrammingError` beside `SQLAlchemyError`, and `Base` from `app.models`. Then replace `is_ready`:

```python
READY = "ready"


def database_state(engine: Engine) -> str:
    """Say whether this version of the service can work with the database as it is now.

    It asks for the tables and columns that this version uses, not for an exact migration.
    A newer database that still has them is fine.
    """
    try:
        with engine.connect() as connection:
            for table in Base.metadata.sorted_tables:
                connection.execute(select(table).limit(0))
    except ProgrammingError:
        return "database not migrated"
    except SQLAlchemyError:
        return "database unavailable"
    return READY
```

In `app/main.py`, import `READY` and `database_state` in place of `is_ready`, and change the body of `ready`. In `app/__init__.py`, change the version to `0.2.0`:

```python
        state = database_state(request.app.state.engine)
        if state != READY:
            response.status_code = 503
        return {"status": state}
```

Start the service with `python -m uvicorn app.main:create_app --factory` in another terminal that has the environment and the same address. Check it with the empty database, migrate, and check again. The service keeps running all the time:

```bash
python ../backend-capstone-study-guide/practice/check.py 0.2 --database-empty
python -m alembic upgrade head
python -m alembic check
python ../backend-capstone-study-guide/practice/check.py 0.2
```

## Expected results

Run on Linux with PostgreSQL 17 in Docker:

```text
Milestone 0.2, database empty: 0 problem(s).
No new upgrade operations detected.
Milestone 0.2, database running: 0 problem(s).
```

`python -m alembic downgrade base` removes the four tables, and `/ready` answers `database not migrated` again. Going up once more brings them back, empty.

`alembic check` compares the tables, columns, types, indexes and foreign keys. With this configuration it does not compare `CHECK` constraints or default values. Its "no new operations" is not a promise that the two are equal.

## Common errors

"Target database is not up to date": run `upgrade head` before `check` or before a new `--autogenerate`. "No module named 'app'": you are not in the folder `my-stockhouse`. Editing a migration that another database already applied: Alembic sees the same number and does nothing there. Write a new one.

## Safety

`downgrade base` deletes the tables with everything in them. It is harmless today, because they are empty. With data, `downgrade` is not an undo: the rows do not come back.

## Guided activity

In the lab terminal, run `python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"` and `python -m alembic upgrade head`. Write each prediction before you run.

1. Add `barcode: Mapped[str] = mapped_column(String(40))` to `Product`, and write no migration. What will `alembic check` say? What would `/ready` say? Undo the change.
2. Delete the line with `balances_never_negative` from the migration, run `downgrade base` and `upgrade head`, and then `alembic check`. What does it say? Find a way to see the difference that it misses.
3. Put the line back, and go down and up again. Then write `docs/decisions/0003-ready-means-the-tables-are-there.md` in your own words, with the options that you refused, and add it to the list in `docs/decisions/README.md`.

Compare with the [answer](../answers/README.md#the-first-migration). For more about the tool, see [migrations with Alembic](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m05/alembic-migrations/README.md).

## Summary

The migration creates the tables, the models describe them, and `check` compares most of the two. Read what was generated, and let `/ready` tell whether this version can work.

## Navigation

[Guide](../../../README.md) · [Previous: Balance and History](../balance-and-history/README.md) · [Next: Seed Data](../seed-data/README.md)
