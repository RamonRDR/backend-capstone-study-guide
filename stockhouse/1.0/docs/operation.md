# Operation

For whoever takes care of the service in the shop. Every command runs in the folder of `compose.shop.yaml`, with `STOCKHOUSE_VERSION` set to the version in use and `COMPOSE_FILE` set to `compose.shop.yaml`.

## The first day

1. `python tools/new_secrets.py` creates the password of the database. Keep a copy of the folder `secrets` in a safe place outside this machine.
2. `docker compose up --detach --wait` starts everything.
3. `docker compose exec api python -m app.users add marina manager` asks for a password with at least 12 characters. Use one account for each person.
4. Record the products and the warehouses. Then type the first count as purchases.

## Is it working?

| Question | How to see it |
|---|---|
| Is the process alive? | `GET /health` answers 200 and the version |
| Can it work now? | `GET /ready` answers 200. A 503 says which part is missing |
| Is every part running? | `docker compose ps --all`: `migrate` ended with 0, and the others are healthy |

## Read the log

`docker compose logs --no-log-prefix api` shows one line of JSON for each request:

    {"time": "2026-12-28T09:15:02.114+00:00", "level": "info", "event": "request", "request": "9f2c41d07be35a18", "method": "POST", "route": "/movements", "status": 201, "ms": 12, "user": 2}

Every answer has the same number in the header `X-Request-ID`. When someone reports a problem, ask for this number, or for the time and the operation, and look for the lines that have it. A line never has a password, a token, a name, an address with its values or the body of a request. `user` is the `id` in the table `users`.

## When something fails

Look first, change later. Start with the first line of this table that is true.

| What you see | Where to look | Usual cause |
|---|---|---|
| Nobody can connect | `docker compose ps --all` | The machine or the container stopped, or the port changed |
| `migrate` ended with an error, and `api` did not start | `docker compose logs migrate` | A migration was refused, and the old version was already replaced. It can come back: see "Going back" in [delivery.md](delivery.md) |
| `api` restarts without end | The last lines of `docker compose logs api` | A setting is missing or wrong, and the message names it |
| 503, `database unavailable` | The line `database unavailable`, field `reason`, and `docker compose logs database` | The database stopped, or the password is not the one of its first start. The service returns by itself when the database returns |
| 503, `database not migrated` | `docker compose logs migrate` | The database is older than the image |
| 500 | The line `defect` with the same number: `error` and `where` | A defect. Open an issue with the number, and no personal data |
| 401 for one person | Whether the person is active, in the table `users` | The token ended, or the person was disabled |
| A number looks wrong | `GET /products/{sku}/movements` as a manager | The history explains it. If it does not, stop and call the team: `queries/disagreements.sql` |

## Copy the data

Every day, and before each new version:

    docker compose exec database pg_dump --username stockhouse --format custom --file /tmp/stockhouse.dump stockhouse
    docker compose cp database:/tmp/stockhouse.dump stockhouse.dump

Give the file a name with the date and keep it on another machine. It has the names of the people and the hashes of their passwords, so protect it like the service.

A copy that was never restored is only a hope. Once a month, restore it in a database of its own, and count:

    docker compose cp stockhouse.dump database:/tmp/restore.dump
    docker compose exec database createdb --username stockhouse rehearsal
    docker compose exec database pg_restore --username stockhouse --dbname rehearsal --exit-on-error /tmp/restore.dump
    docker compose exec database psql --username stockhouse --dbname rehearsal --command "SELECT count(*) FROM movements"
    docker compose exec database dropdb --username stockhouse rehearsal

## A person leaves

`docker compose exec api python -m app.users disable ana` ends the open tokens at once. The account is never deleted, because the history points to it.
