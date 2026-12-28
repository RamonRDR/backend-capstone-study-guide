# Everything with One Command

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Start the API and the database from a clean copy with one command

## Prerequisites

[An Image for Stockhouse](../an-image-for-stockhouse/README.md), with everything committed and the service of `uvicorn` stopped, because the port 8000 is needed. Without Docker, read the outputs and answer items 1 to 3 of the activity on paper.

## Concepts

To start Stockhouse today, a person starts PostgreSQL, waits, sets the address, migrates and starts the service, in this order. Someone who forgets the migration sees 503. Someone who does not wait sees an error of connection. Instructions with an order inside are a program that people run by hand.

`compose.yaml` writes this order down. It has three services, and each one waits for a **fact**, not for a time:

| Service | Waits for | Then |
|---|---|---|
| `database` | Nothing | Keeps running, and says when it answers |
| `migrate` | `service_healthy`: the database answers | Runs once and ends |
| `api` | `service_completed_successfully`: the migration ended with 0 | Keeps running, and is healthy when `/ready` answers 200 |

`migrate` and `api` use the same image with different commands. Both run with files that they cannot change (`read_only`) and without the extra powers of Linux (`cap_drop`), because the service needs neither. The cost is one more file to keep right. In return, it is tested each time someone starts the project.

## Examples

The new `compose.yaml` takes the place of the one from M00. The project name and the volume are the same, so your data stays:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/compose.yaml .
docker compose up --build --detach --wait
docker compose ps --all --format "table {{.Service}}\t{{.Status}}\t{{.Ports}}"
docker compose run --rm api python -m app.seed
```

Then ask, as a client does. In PowerShell, write `curl.exe`:

```bash
curl http://127.0.0.1:8000/ready
docker compose exec api id -u
```

## Expected results

Run on Linux with Docker and shortened. The whole start took 6 s here, with the packages already in a layer:

```text
SERVICE    STATUS                     PORTS
api        Up 2 seconds (healthy)     127.0.0.1:8000->8000/tcp
database   Up 9 seconds (healthy)     127.0.0.1:5433->5432/tcp
migrate    Exited (0) 3 seconds ago

0 movements added.
{"status":"ready"}
10001
```

`Exited (0)` is the good result for `migrate`: it did its work and left. With a new database, the seed says `7 movements added.` From now on, to work outside the container, start only the database with `docker compose up --detach --wait database`.

## Common errors

"Port is already allocated": `uvicorn` is still running, or set `STOCKHOUSE_PORT` to another number. Changing the code and starting without `--build`: the old image runs, and the change "does not work". Reading `Exited (0)` as a failure. Forgetting `--wait`: the command returns before the service is ready, and the next one fails.

## Safety

Every port is open only to `127.0.0.1`. Without this address in front, the port would be open to your network, with a public password behind it. `docker compose down` keeps the data. `docker compose down --volumes` deletes the database of the project of that folder.

## Guided activity

Commit. Then make a second copy, which you may break without touching your data:

```bash
git clone . ../stockhouse-clean
cd ../stockhouse-clean
```

Compose reads a file `.env` of the folder. Create it there, with another name, another image and other ports:

```text
COMPOSE_PROJECT_NAME=stockhouse-clean
STOCKHOUSE_VERSION=clean
STOCKHOUSE_PORT=8001
STOCKHOUSE_DB_PORT=5434
```

Start it with the same command. Then predict and try. Between the items, run `docker compose down --volumes` and `git restore compose.yaml`.

1. `docker compose exec api touch /srv/stockhouse/x`, and then the same with `/tmp/x`. What would you do if the service needed to write a file one day?
2. In the address, change `@database:5432` to `@127.0.0.1:5432`, "because the database is on my machine". Which service fails first, and what happens to `api`?
3. In `migrate`, change `service_healthy` to `service_started`. Start from an empty database three times. Would you accept this change if it works?

At the end, run `docker compose down --volumes` there, go back to `my-stockhouse` and delete the folder `stockhouse-clean`. Compare with the [answer](../answers/README.md#everything-with-one-command).

## Summary

One command starts everything because the order is written as facts: the database answers, the migration succeeded, the service is ready. A step that fails stops the ones after it.

## Navigation

[Guide](../../../README.md) · [Previous: An Image for Stockhouse](../an-image-for-stockhouse/README.md) · [Next: Configuration per Environment](../configuration-per-environment/README.md)
