# M07: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## An Image for Stockhouse

1. With `.dockerignore`, the same four names appear: the list still decides, and `COPY . .` can only copy what passed. Without it, everything enters:

```text
.env
.git
.gitignore
.venv
Dockerfile
alembic.ini
app
call.py
...
```

`docker run --rm stockhouse:lab cat .env` prints the invented password. Here the image also grew from 261 to 350 MB. The two protections are independent: naming each folder in `COPY` protects while nobody changes the `Dockerfile`, and `.dockerignore` protects when someone does.

2. A layer is reused only while everything before it is equal. In the changed order, the comment comes before the packages, so they are installed again: 10 s here. In the original order, only `COPY app app` runs again, and the build took 1 s. The times vary, and the difference is paid at every small change.

3. You gain corrections without work, on the day of some build. You lose the answer to "what changed?": the same commit gives different images, and a new problem can arrive without a line in the history. With the digest, the correction is a commit, with its tests. The price is that someone must remember it, so write in your plan who looks and how often.

[Back to the lesson](../an-image-for-stockhouse/README.md)

## Everything with One Command

1. Both are refused:

```text
touch: cannot touch '/srv/stockhouse/x': Read-only file system
touch: cannot touch '/tmp/x': Read-only file system
```

The first one would also be refused without `read_only`, because the user 10001 does not own the folder. If the service needed a file, open one place for it: `tmpfs` for something temporary, or a volume for something that must stay. Do not remove the protection of everything else.

2. `migrate` fails, and `api` never starts:

```text
connection to server at "127.0.0.1", port 5432 failed: Connection refused

stockhouse-clean-api-1        Created
stockhouse-clean-database-1   Up 4 seconds (healthy)
stockhouse-clean-migrate-1    Exited (1) Less than a second ago
```

Inside a container, `127.0.0.1` is the container itself. The other service is reached by its name. The status already says where to look: the first one that did not succeed, with `docker compose logs migrate`.

3. It worked six times out of six here, so you probably saw no difference. Do not accept it. `service_started` says only that the process began. PostgreSQL was ready before Alembic asked, by luck of the times of this machine. On a slower disk the order can be the other one, and the failure would appear on the first day of someone else. This is the same trap as the threads of M06: a result that depends on who is faster.

[Back to the lesson](../everything-with-one-command/README.md)

## Configuration per Environment

1. Run on Linux:

```text
1 starts: Settings(practice=True)
2 stops: The password in STOCKHOUSE_DATABASE_URL is public. Choose another one, or set STOCKHOUSE_ENVIRONMENT=practice on your own machine
3 starts: Settings(practice=False)
4 stops: STOCKHOUSE_ENVIRONMENT must be practice or shop
5 stops: Set STOCKHOUSE_DATABASE_URL or STOCKHOUSE_DATABASE_URL_FILE, and not both
6 starts: Settings(practice=False)
```

In line 5, the service could choose one of the two. It refuses, because whoever set both has a wrong idea about which one is used.

2. The last one: `123456` passes. The check knows only one bad password, the public one, and says nothing about the others. A list of bad passwords would never end. The better answer is that no person chooses it: `new_secrets.py` creates a random one. Write this limit in the consequences of the decision.

3. The database keeps the password of its first start, in its volume. The new file locks the service out, and `migrate` fails:

```text
FATAL:  password authentication failed for user "stockhouse"
```

This is why the tool refuses, and why the folder needs a safe copy. To change the password for real, change it first in PostgreSQL, with `ALTER ROLE`, and then in the files.

4. A good page has the three options (two images, a setting that protects, a setting that opens), says what happens in each one when someone forgets, and admits that the check knows one password only.

[Back to the lesson](../configuration-per-environment/README.md)

## When to Migrate

1. With the lock, the seven tests pass in 2 s here. Without it, one fails after the 20 seconds that it waits:

```text
E       AssertionError: nobody waited for the lock
FAILED tests/test_migrations.py::test_two_versions_that_start_together_migrate_one_at_a_time
1 failed, 6 passed in 21.27s
```

The test plays the first copy: it holds the lock and waits until PostgreSQL says that the migration is blocked. It is the technique of [Testing Simultaneous Requests](../../m06/testing-simultaneous-requests/README.md), so it fails every time and not one time in three.

2. The migration fails in the same way in both, because `Cable, 10 metres` has 16 characters:

```text
psycopg.errors.CheckViolation: check constraint "products_short_name" of relation "products" is violated by some row
```

| Way | `migrate` | `/ready` afterwards |
|---|---|---|
| A | Failed | 200: the old version never stopped |
| B | Failed | No answer: the old container was already replaced, and the new one did not start |

In way B nobody sells until someone acts. The database is safe in both: the migration ran in one transaction, and the version is still 0004.

3. One example, shortened: "The migration is a step of the delivery, with the same image. We refused the person, who forgets, and the start of the service, because each copy tries. In practice, one command is enough. In the shop, we run `migrate` first and then `up`, so that a refused migration does not stop the sales. For this, the old version must work with the new tables, so each migration only adds, and what is removed waits for a later version."

A good page names who runs it, what happens when it fails, the condition that M03 taught about two neighbour versions, and what the lock does not protect.

[Back to the lesson](../when-to-migrate/README.md)

## The Project Pipeline

1. Step 2, `alembic check`. The clean copy has the model and not the migration:

```text
FAILED: New upgrade operations detected: [('add_column', None, 'products', Column('unit', String(length=20), table=<products>))]
```

Two tests would also fail, but the first red step already says what is missing. No command on that person's machine could see it, because the file was there.

2. Only step 4. All the tests pass, because `httpx2` is in `dev.txt`. The image installs `runtime.txt`, and `api` stops:

```text
ModuleNotFoundError: No module named 'httpx2'
```

3. The last command, which prints 0 in place of 10001. The service starts and answers 200, so without this check nobody would notice.

4. None. The suite went from 14 to 20 s here, and a green pipeline does not show that. Nobody asked for a number of seconds in the requirements, so nothing checks it. If Marina asks for one, it becomes a requirement and then a step. Do not add a limit of time only because it is possible: on a shared machine it would fail by luck.

5. Here the judge took 50 s, against 15 s of the suite. The milestone runs it when the suite changes and before a delivery. It judges the tests, not the change, so a normal change learns nothing from it. "At every change" is also defensible while one minute does not bother anyone. "Never" is not: a judge that nobody runs is only a file.

[Back to the lesson](../the-project-pipeline/README.md)

## From Commit to Version

1. The step "The version is the same everywhere" returned to `pipeline.yml`. `python -m pytest -q` passes, with seven more tests, those of `test_version.py`.

2. Only the first one passes. In the same order:

```text
0.6.0
app/__init__.py says 0.6.0, and the tag says 0.6.0, without the v
app/__init__.py says 0.6.0, and the tag says 0.6
app/__init__.py says 0.6.0, and the tag says 0.5.0
```

`release.yml` starts for tags like `v0.6`, and this step stops it before any image exists. The name `0.6.0` does not even start it, because the workflow waits for a `v`.

3. The first three enter, because someone will use them or meet them. The lock enters as a result and not as a technique: "Several copies may start the migrations together: they run one at a time". The pipeline and the name of a test stay out: nobody outside the team sees them, and the history of Git has them. The complete entry of the guide is in [CHANGELOG.md](../../../stockhouse/0.6/CHANGELOG.md).

A good entry starts with what forces someone to act, uses no name of a function, and says "no operation of the API changed" when that is true.

4. "Nobody saw it" cannot be checked. Whoever already has the image keeps the old one, with the same name, and two different things then answer `0.6.0` in `/health`. Deliver 0.6.1, with a line that says what was wrong. The mistake stays visible for an hour, and the confusion would last much longer.

[Back to the lesson](../from-commit-to-version/README.md)

## Going Back a Version

1. No. The step `migrate` of the old image does not know the number that the database has, and `api` waits for its success:

```text
FAILED: Can't locate revision identified by '0005'
service "migrate" didn't complete successfully: exit 255
```

This is a good discovery to make on a quiet day. The way back of the example worked with the usual command only because 0.5 and 0.6 have the same migrations.

2. The service starts, and `/ready` says `ready`: every column is there. The list of products works. The reservation does not:

```text
{"status":"ready"}
500 {"type":"/problems/internal","title":"The service failed","status":500,"detail":"The failure was recorded. Trying again may not help."}
```

Version 0.6 promises three states in its contract, and FastAPI refuses to send a fourth one. No table is wrong. One **row** closed the way back, and only for the requests that touch it.

3. PostgreSQL refuses, and the database stays in 0005:

```text
psycopg.errors.CheckViolation: check constraint "reservations_known_state" of relation "reservations" is violated by some row
```

Someone must first translate the rows, and then the way is open:

```bash
python tools/sql.py "UPDATE reservations SET state = 'released' WHERE state = 'expired'"
python -m alembic downgrade 0004
```

The units are right in both cases, because neither state sets anything aside. What is lost is the difference between "someone released it" and "nobody came", for ever. That is a question for Marina, not for you alone. Compare with the transfer of M06: there, no honest translation existed.

4. If the defect of 0.7 stops the sales, go back in the code only, with `--no-deps`: the sales return, and a few reservations answer 500 until the correction. If the defect is small, go forward with 0.7.1. Going back in the database is the last choice. To keep the way open, use two deliveries, as M03 did with a column: 0.7 learns to **read** `expired` and nobody writes it yet; 0.8 begins to write it. Then 0.8 can go back to 0.7.

5. An example:

| From | To | Possible? |
|---|---|---|
| 0.6 | 0.5 | Yes, with the usual command: same migrations. The public password is accepted again |
| 0.6 | 0.3 | It would start, without any login. Do not do it |
| A version with a new migration | The one before it | Only if it reads the new rows, and with `--no-deps api` |

A good section names the command, says what is lost in each line, and has one line that says no.

[Back to the lesson](../going-back/README.md)

## Proof on a Clean Machine

1. and 3. A README that passes, for the way with Docker. It is short, and each command has what appears after it:

```markdown
# Stockhouse

The stock of a company with more than one warehouse. Lumen Supplies and its people are invented.

## Start it

You need Docker with Compose.

    docker compose up --build --detach --wait
    docker compose run --rm api python -m app.seed

The second command says `7 movements added.` Open http://127.0.0.1:8000/docs. In `POST /login`, send the
user `marina` with the password `practice-only`, which is public and only for practice. Copy the `token` to
the button Authorize, and try `GET /products`: it answers three products, with 25 lamps.

## Run the tests

You need Python 3.12 or later. In a new environment, install `requirements/dev.txt` with `--require-hashes`.
Set `STOCKHOUSE_ENVIRONMENT` to `practice` and `STOCKHOUSE_DATABASE_URL` to
`postgresql+psycopg://stockhouse:practice-only@127.0.0.1:5433/stockhouse`. Then: `python -m pytest`

## Stop it

`docker compose down` keeps the data. With `--volumes`, it deletes the practice database.
```

These are the stops found here with the first version, and the ones that come next if you run the tests:

| Step | What happened | What was missing |
|---|---|---|
| Log in | 401 | The sample data |
| `python -m pytest` | `STOCKHOUSE_DATABASE_URL must be set`, in more than a hundred tests | The address |
| The same, with the address | `The password in STOCKHOUSE_DATABASE_URL is public` | `STOCKHOUSE_ENVIRONMENT` |

Without Docker, "Start it" has more steps: create the user and the database, create the environment, install, set the two variables, `python -m alembic upgrade head`, `python -m app.seed` and `python -m uvicorn app.main:create_app --factory`. The step that people forget most is the migration, and `/ready` answers `database not migrated`.

Your list is good if it has at least one stop that surprised you, each stop became a line of the README and not a repair in the clone, and the last round had none. An empty list in the first round usually means that you helped with what you know.

4. and 5. Here, on Linux with PostgreSQL 17 in Docker, with four cores and a judge of 75 s:

```text
Milestone 0.6, database running: 0 problem(s).
189 passed in 15.43s
14 of 14 defects caught.
0.6.0
```

Your numbers of tests and defects are a little higher if you kept your own additions. The comparison of `app` names only `settings.py`, with the `.strip()` of M00, besides `__pycache__` folders. M08 returns to this README for a reader who will take care of the service, and not only start it.

[Back to the lesson](../a-clean-machine/README.md)
