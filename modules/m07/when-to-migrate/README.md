# When to Migrate

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Run the migrations once, before the new version, even when several copies start together

## Prerequisites

[Configuration per Environment](../configuration-per-environment/README.md), with everything committed, the database running and the two variables set in the terminal. The experiment and the test need only Python. In item 2 of the activity, there is a way without Docker.

## Concepts

M03 decided **how** to change a table that is in use. Now decide **who** runs the migration, and at which moment. There are three common answers:

| Who | Good | Bad |
|---|---|---|
| A person, by hand | Simple | One day it is forgotten |
| The service, when it starts | Never forgotten | Every copy tries, and the service needs permission to change tables all its life |
| A step of the delivery, before the service | Runs once, and a failure stops the delivery | One more step to maintain |

Stockhouse uses the third one: it is the service `migrate` of `compose.yaml`. "Once" is a wish, however. Two people may deliver at the same time, or two machines may start together. Alembic reads the current version, decides what is missing and runs it. If two copies read before either one writes, both decide the same. This is the two sellers of Marina again, with tables in place of lamps.

The cure is also the same, a lock. There is no row to lock yet, so PostgreSQL offers an [advisory lock](https://www.postgresql.org/docs/17/explicit-locking.html): a lock on a number that you choose. It is released at the end of the transaction. PostgreSQL does not force anyone to ask for it, so it protects only who uses `migrations/env.py`.

## Examples

See the problem first. Save this as `together.py`. It works in a schema `lab`, which it creates and deletes:

```python
"""Four copies of a new version start together, in an empty schema. How many can migrate?"""
import os
import subprocess
import sys

import psycopg

from app.settings import load_settings

url = load_settings().database_url
migrate = [sys.executable, "-m", "alembic", "upgrade", "head"]
environment = dict(os.environ, STOCKHOUSE_DATABASE_URL=url + "?options=-csearch_path%3Dlab")
reasons = set()
with psycopg.connect(url.replace("+psycopg", ""), autocommit=True) as connection:
    for attempt in range(1, 6):
        connection.execute("DROP SCHEMA IF EXISTS lab CASCADE")
        connection.execute("CREATE SCHEMA lab")
        copies = [subprocess.Popen(migrate, env=environment, stderr=subprocess.PIPE, text=True) for _ in range(4)]
        errors = [copy.communicate()[1] for copy in copies]
        print("attempt", attempt, "worked:", sum(copy.returncode == 0 for copy in copies), "of 4")
        reasons.update(line for error in errors for line in error.splitlines() if line.startswith("psycopg.errors"))
    connection.execute("DROP SCHEMA lab CASCADE")
print("\n".join(sorted(reasons)))
```

Run it with `python together.py`. Then, in `migrations/env.py`, write the lock between `begin_transaction` and `run_migrations`, and run it again:

```python
            with context.begin_transaction():
                # One at a time in each schema: whoever comes second waits here, and then finds nothing left to do.
                context.execute("SELECT pg_advisory_xact_lock(hashtext('stockhouse ' || current_schema()))")
                context.run_migrations()
```

## Expected results

Before and after, on Linux with PostgreSQL 17 in Docker. The first numbers change at each run:

```text
attempt 1 worked: 3 of 4
attempt 2 worked: 1 of 4
attempt 3 worked: 2 of 4
attempt 4 worked: 2 of 4
attempt 5 worked: 1 of 4
psycopg.errors.UniqueViolation: duplicate key value violates unique constraint "pg_type_typname_nsp_index"

attempt 1 worked: 4 of 4
attempt 2 worked: 4 of 4
attempt 3 worked: 4 of 4
attempt 4 worked: 4 of 4
attempt 5 worked: 4 of 4
```

Without the lock, nothing was damaged here: PostgreSQL refused the second table with the same name. But a copy that failed is a delivery that stops, with a message that nobody understands. A migration that changes rows might not be refused.

## Common errors

Taking the lock after `run_migrations`, or in another transaction: it protects nothing. Trusting the lock for SQL typed by hand. Migrating in `create_app`: with four processes, four migrations. Reading "nothing failed today" as proof: with two copies, the problem is only rarer.

## Safety

`together.py` deletes the schema `lab` of the database of your address. Use it only with the practice database. In the shop, make the copy of the data **before** the migration: no lock brings a row back.

## Guided activity

1. Delete `together.py`, whose result depends on luck. Copy the test that does not, and run it. Then remove the line of the lock, predict the message and how long the test waits, run it and put the line back:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/tests/test_migrations.py tests/
python -m pytest -q tests/test_migrations.py
```

2. Commit. Now a migration that the real data refuses. Create `migrations/versions/0005_lab.py`:

```python
"""lab: short names only"""
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(op.f("products_short_name"), "products", "char_length(name) <= 12")


def downgrade() -> None:
    op.drop_constraint(op.f("products_short_name"), "products", type_="check")
```

With the service of `compose.yaml` running, deliver in two ways, and after each one ask `curl http://127.0.0.1:8000/ready`. Way A builds and migrates first. Way B is the usual command. In which one can Marina still sell?

```bash
# Way A
docker compose build
docker compose run --rm migrate
# Way B
docker compose up --build --detach --wait
```

Without Docker, way A is `python -m alembic upgrade head` in one terminal while `uvicorn` runs in another. Way B is to stop `uvicorn`, migrate, and start it only if the migration works.

3. Delete the file and start the service again. Then write decision 0008: who migrates, the options that you refused, and which order you would use in the shop. What must be true about the new tables for way A to be possible?

Compare with the [answer](../answers/README.md#when-to-migrate).

## Summary

Migrate in one step of the delivery, before the new version, and stop the delivery when it fails. A lock turns "once" from a wish into a fact, for everyone who uses the same door.

## Navigation

[Guide](../../../README.md) · [Previous: Configuration per Environment](../configuration-per-environment/README.md) · [Next: The Project Pipeline](../the-project-pipeline/README.md)
