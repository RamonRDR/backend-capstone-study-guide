# Preparing the Environment

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Install the locked packages and start PostgreSQL with Docker or without it

## Prerequisites

[The Stockhouse Project](../the-stockhouse-project/README.md), [Python 3.12](https://www.python.org/downloads/) or later, and [Docker](https://docs.docker.com/get-started/get-docker/) or [PostgreSQL 17](https://www.postgresql.org/download/). You need only one of the last two.

## Concepts

The service has three parts to prepare: its packages, a database server and the address that joins them.

- **Packages:** `requirements/dev.in` has the few that we chose. `requirements/dev.txt` is made from it and locks every package with its exact version and a hash of its content. With `--require-hashes`, pip refuses a file that is different from the one we tested.
- **Server:** PostgreSQL is a program that keeps running and waits for connections. This is different from SQLite, which is only a file. A server can be stopped, busy or out of reach, and your service must live with that.
- **Address:** user, password, machine, port and database name, in one environment variable. The code stays the same on every machine, and only the address changes.

## Examples

First, bring the list of packages and the database file to your folder, and enter it. These commands work in Bash and in PowerShell. If `python` does not exist on your Linux or macOS machine, use `python3` to create the environment:

```bash
cp -r backend-capstone-study-guide/stockhouse/requirements my-stockhouse/
cp backend-capstone-study-guide/stockhouse/compose.yaml my-stockhouse/
cd my-stockhouse
python -m venv .venv
```

Activate the environment. In Bash:

```bash
source .venv/bin/activate
```

In PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the packages:

```bash
python -m pip install --require-hashes -r requirements/dev.txt
```

With Docker, one command starts PostgreSQL and waits until it answers:

```bash
docker compose up --detach --wait
docker compose ps
```

Without Docker, open `psql` as the administrator of your PostgreSQL and create the same user and database. On Linux the command is usually `sudo -u postgres psql`. On Windows, open "SQL Shell (psql)" from the Start menu:

```sql
CREATE ROLE stockhouse LOGIN PASSWORD 'practice-only';
CREATE DATABASE stockhouse OWNER stockhouse;
```

Then set the address. Docker uses port 5433 here, so that it does not collide with a PostgreSQL that you already have. In Bash:

```bash
export STOCKHOUSE_DATABASE_URL="postgresql+psycopg://stockhouse:practice-only@127.0.0.1:5433/stockhouse"
```

In PowerShell:

```powershell
$env:STOCKHOUSE_DATABASE_URL = "postgresql+psycopg://stockhouse:practice-only@127.0.0.1:5433/stockhouse"
```

Without Docker, write 5432 in place of 5433. That is the usual port of an installed PostgreSQL.

## Expected results

The tests of the milestone use the three parts together, so they are the best check of the environment:

```bash
python -m pytest -q
```

The time changes at each run:

```text
.........                                                                [100%]
9 passed in 0.20s
```

This was run on Linux with PostgreSQL 17 in Docker. The project runs the same tests on Windows, with PostgreSQL installed directly, at each change.

## Common errors

"STOCKHOUSE_DATABASE_URL must be set": the variable exists only in the terminal where you wrote it, so set it again in each new one. "No module named pytest": the environment is not active. PowerShell refuses to run `Activate.ps1`: allow it for this window only with `Set-ExecutionPolicy -Scope Process RemoteSigned`. "Port is already allocated": something else uses 5433. Set `STOCKHOUSE_DB_PORT` to another number before `docker compose up`, and use the same number in the address.

## Safety

The password `practice-only` is public. It is acceptable because the container listens only on `127.0.0.1` and holds invented data. Never use it for anything else. `docker compose stop` keeps the data. `docker compose down --volumes` deletes the practice database of Stockhouse, with everything in it.

## Guided activity

With the nine tests passing, break one part at a time. Before each run, write what you expect: how many tests fail, and which message you will see. Then put everything back.

1. Change the port of the address to 1, where nothing listens, and run the tests.
2. Remove the variable and run the tests. In Bash, use `unset STOCKHOUSE_DATABASE_URL`. In PowerShell, use `Remove-Item Env:STOCKHOUSE_DATABASE_URL`.

Which of the two situations is easier to understand from the message, and why? Compare with the [answer](../answers/README.md#preparing-the-environment).

## Summary

Locked packages, a running PostgreSQL and one address are all that Stockhouse needs. The tests use the three together, so run them first when something looks wrong.

## Navigation

[Guide](../../../README.md) · [Previous: The Stockhouse Project](../the-stockhouse-project/README.md) · [Next: Running the First Milestone](../running-the-first-milestone/README.md)
