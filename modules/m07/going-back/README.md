# Going Back a Version

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Go back to the previous image and explain when the database makes it impossible

## Prerequisites

[From Commit to Version](../from-commit-to-version/README.md), with the images `stockhouse:0.5.0` and `stockhouse:0.6.0`, the tag `v0.5.0`, and the two variables of the practice set. Without Docker, the old version runs from its own folder, as the example shows.

## Concepts

The new version has a serious defect, and Marina is waiting. The first idea is "put the old one back". For the code this is easy: the old image still exists and did not change. The database did. It has the new tables, and also what people recorded since the delivery. There is no old database to put back, only the one of now.

So there are three ways, and they do not cost the same:

| Way | When it is possible | What is lost |
|---|---|---|
| Back in the code only | The old version understands the tables **and the rows** of now | The new functions |
| Back in the database too, with `downgrade` | No row uses what will be removed | What the new version recorded in the new places |
| Forward, with a correction | Always, if there is time to write and test it | Time, with the defect in the shop |

Putting back the copy of the database made before the migration is a fourth way, for a disaster: it loses every sale since then. The best moment to choose is before the delivery, when nobody is waiting.

## Examples

Go from 0.6 to 0.5 for real. Between them no table changed. Choose the version and start it. In Bash:

```bash
export STOCKHOUSE_VERSION=0.6.0
docker compose up --detach --wait
python call.py ana POST /movements sku=CABLE-10 warehouse=NORTH reason=sale quantity=5
export STOCKHOUSE_VERSION=0.5.0
docker compose up --detach --wait
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/ready
python call.py marina GET "/products/CABLE-10/movements?limit=1"
```

In PowerShell, the two lines of the version are `$env:STOCKHOUSE_VERSION = "0.6.0"` and `$env:STOCKHOUSE_VERSION = "0.5.0"`, and `curl` is `curl.exe`. There is no `--build`: going back must never build anything.

Without Docker, sell with your service of today, stop it, and start the old code against the same database. Then ask in the same way:

```bash
git worktree add ../stockhouse-before v0.5.0
cd ../stockhouse-before
python -m uvicorn app.main:create_app --factory
```

## Expected results

Both ways were run on Linux with PostgreSQL 17 in Docker:

```text
201 {"id":8,"sku":"CABLE-10","warehouse":"NORTH","change":-5,"reason":"sale","balance":60}
{"status":"ok","version":"0.5.0"}
{"status":"ready"}
200 {"items":[{"id":8,"warehouse":"NORTH","change":-5,"reason":"sale","created_at":"2026-12-28T08:29:13.217104Z","by":"ana"}],"next":8}
```

The sale made with 0.6 is there, read by 0.5. Nothing was lost except what 0.6 brought, which includes the refusal of the public password. A way back also takes the protections away: write that beside it.

## Common errors

Trying the way back for the first time during the problem. Building the old version again: it may not be the same any more. Running `downgrade` first "to be clean": the running version may need what you remove. Trusting only `/ready`: it asks for tables and columns, and never reads your rows.

## Safety

The activity changes the practice database and puts it back at the end. In a real shop, make a copy of the data before any of the three ways, because an `UPDATE` done in a hurry has no way back either.

## Guided activity

Imagine version 0.7: a reservation that nobody collects becomes `expired`. Choose version `0.6.0` again and start it. Without Docker, go back to `my-stockhouse` and start your service of today. Reserve two lamps, and keep the `id` of the answer:

```bash
python call.py ana POST /reservations sku=LAMP-E27 warehouse=NORTH quantity=2 reference=ORDER-9
```

Create the migration of 0.7, `migrations/versions/0005_lab.py`:

```python
"""lab: a reservation may expire"""
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

STATE = op.f("reservations_known_state")


def upgrade() -> None:
    op.drop_constraint(STATE, "reservations", type_="check")
    op.create_check_constraint(STATE, "reservations", "state IN ('open', 'released', 'delivered', 'expired')")


def downgrade() -> None:
    op.drop_constraint(STATE, "reservations", type_="check")
    op.create_check_constraint(STATE, "reservations", "state IN ('open', 'released', 'delivered')")
```

Apply it, and do with SQL what version 0.7 would do:

```bash
python -m alembic upgrade head
python tools/sql.py "UPDATE reservations SET state = 'expired' WHERE reference = 'ORDER-9'"
```

Now 0.7 has a defect, and you want 0.6 back. Predict each result, and then try:

1. `docker compose down`, and then `docker compose up --detach --wait` with the image 0.6.0. Does `api` start? Without Docker, run `python -m alembic upgrade head` in `stockhouse-before`, which does not know 0005 either.
2. `docker compose up --detach --wait --no-deps api`, which skips `migrate`. What does `/ready` say? What does `python call.py ana GET /reservations/1` answer, with your `id`? And `GET /products`?
3. `python -m alembic downgrade 0004`. Does it work? What would you have to do first, and what would Marina lose?
4. Choose one of the three ways for this case, and say how 0.7 could have been delivered so that the way back stayed open.
5. Write the section "Going back" in `docs/delivery.md`: from which version to which, is it possible, and with which command?

To clean up, first finish item 3 as the answer shows, and only then delete `0005_lab.py`. Remove the other folder with `git worktree remove ../stockhouse-before`, if you made it, and take `STOCKHOUSE_VERSION` out of the terminal: `unset STOCKHOUSE_VERSION` in Bash, `Remove-Item Env:STOCKHOUSE_VERSION` in PowerShell. Compare with the [answer](../answers/README.md#going-back-a-version).

## Summary

The code goes back in seconds, and the data does not. The way back is open while the old version understands the tables and the rows of now. Decide it, try it and write it down before the delivery.

## Navigation

[Guide](../../../README.md) · [Previous: From Commit to Version](../from-commit-to-version/README.md) · [Next: Proof on a Clean Machine](../a-clean-machine/README.md)
