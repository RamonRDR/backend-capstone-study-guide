# Logs and Diagnosis

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

What to look at when something fails, from the outside to the inside. Look first, and change later.

## Request line

Records each request in one line of JSON: when, which operation, which answer, how long and the number of the person.

**Syntax**

```json
{"time": "UTC", "level": "info", "event": "request", "request": "NUMBER", "method": "METHOD",
 "route": "PATTERN", "status": 200, "ms": 0, "user": 0}
```

**Example**

```json
{"time": "2026-12-28T08:17:15.116+00:00", "level": "info", "event": "request", "request": "1a730b84d364f35f",
 "method": "POST", "route": "/movements", "status": 409, "ms": 8, "user": 2}
```

**Caution:** `route` is the pattern, such as `/products/{sku}/balances`, and not the address. The product that was asked for is not in the log, on purpose.

**Learn:** [Logs That Answer Questions](../../modules/m08/logs-that-answer-questions/README.md) · [Documentation](https://docs.python.org/3/library/logging.html#logging.Formatter.format)

## Search by request number

Finds every line of one request, with the number that the client received in `X-Request-ID`.

**Syntax**

```bash
docker compose logs --no-log-prefix api | grep NUMBER            # Bash
docker compose logs --no-log-prefix api | Select-String NUMBER   # PowerShell
```

**Example**

```text
(the two lines of one request, shortened)
{"level": "warning", "event": "database unavailable", "request": "39bc951450d07e34", "reason": "connection failed: ..."}
{"level": "error", "event": "request", "request": "39bc951450d07e34", "route": "/products", "status": 503}
```

**Caution:** Without the number, ask for the time and the operation. The time in the log is UTC. Without Docker, the lines are in the terminal of the service.

**Learn:** [Logs That Answer Questions](../../modules/m08/logs-that-answer-questions/README.md) · [Documentation](https://docs.docker.com/reference/cli/docker/compose/logs/)

## docker compose ps --all

Shows whether each part is running, also the ones that stopped. It is the first look when nobody can connect.

**Syntax**

```bash
docker compose ps --all
```

**Example**

```text
(two columns)
SERVICE    STATUS
api        Up 2 seconds (healthy)
database   Up 7 seconds (healthy)
migrate    Exited (0) 3 seconds ago
```

**Caution:** `Exited (0)` is right for `migrate`, which runs once. Without `--all`, a part that stopped does not appear.

**Learn:** [Diagnosing a Failure](../../modules/m08/diagnosing-a-failure/README.md) · [Documentation](https://docs.docker.com/reference/cli/docker/compose/ps/)

## RuntimeError at startup

The service stops at once when a setting is missing or wrong. The message names the variable and never shows its value.

**Syntax**

```text
RuntimeError: VARIABLE must be ...
```

**Example**

```text
RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
```

**Caution:** The useful line is the last one of the traceback. A variable that you set in another terminal does not exist in this one.

**Learn:** [Configuration per Environment](../../modules/m07/configuration-per-environment/README.md) · [Documentation](https://docs.python.org/3/library/os.html#os.environ)

## database unavailable

The service is alive and cannot reach PostgreSQL. The field `reason` keeps what the network or PostgreSQL said.

**Syntax**

```text
GET /ready gives 503 and {"status":"database unavailable"}
```

**Example**

```json
{"level": "warning", "event": "database unavailable", "request": "39bc951450d07e34",
 "reason": "connection failed: connection to server at \"127.0.0.1\", port 5433 failed: Connection refused"}
```

**Caution:** Start the database, not the service: it reconnects by itself. If `reason` speaks of the password, the address and the database disagree.

**Learn:** [Diagnosing a Failure](../../modules/m08/diagnosing-a-failure/README.md) · [Documentation](https://docs.sqlalchemy.org/en/21/core/pooling.html#disconnect-handling-pessimistic)

## database not migrated

PostgreSQL answers, but a table or a column of this version is missing. The database is older than the code.

**Syntax**

```bash
python -m alembic current
python -m alembic upgrade head
```

**Example**

```text
GET /ready
503 {"status":"database not migrated"}

(after python -m alembic upgrade head)
200 {"status":"ready"}
```

**Caution:** With Compose, read `docker compose logs migrate` first. Check also that the address is the one of the right database.

**Learn:** [Diagnosing a Failure](../../modules/m08/diagnosing-a-failure/README.md) · [Documentation](https://alembic.sqlalchemy.org/en/latest/tutorial.html#getting-information)

## defect line

Explains a 500: the type of the error and the lines of our code that it crossed, with the number of the request.

**Syntax**

```json
{"level": "error", "event": "defect", "request": "NUMBER", "error": "TYPE", "where": "FILE:LINE"}
```

**Example**

```json
{"time": "2026-12-28T08:18:55.685+00:00", "level": "error", "event": "defect",
 "request": "0f4018862dfbf368", "error": "RuntimeError", "where": "routes.py:104"}
```

**Caution:** The message of the error is not there, because it could carry the data of someone. Reproduce the defect in practice to see it.

**Learn:** [Diagnosing a Failure](../../modules/m08/diagnosing-a-failure/README.md) · [Documentation](https://docs.python.org/3/library/traceback.html#traceback.extract_tb)

## A number looks wrong

Asks the history before anyone corrects the balance. As a manager, read the movements of the product, and then look for disagreements.

**Syntax**

```text
GET /products/{sku}/movements
python tools/sql.py queries/disagreements.sql
```

**Example**

```json
{"items": [{"id": 9, "warehouse": "NORTH", "change": -1, "reason": "correction", "by": "marina"},
           {"id": 8, "warehouse": "NORTH", "change": -10, "reason": "sale", "by": "ana"}], "next": 8}
```

**Caution:** If the history explains the number, count the shelf and record a correction. If it does not, stop: it is a defect, and an `UPDATE` by hand would hide it.

**Learn:** [Balance and History](../../modules/m03/balance-and-history/README.md) · [Documentation](https://www.postgresql.org/docs/17/functions-comparison.html)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Container and Pipeline Commands](../container-and-pipeline-commands/README.md) · [Next: Delivery Checklists](../delivery-checklists/README.md)
