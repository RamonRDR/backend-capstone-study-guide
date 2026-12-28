# Stockhouse

The stock of a company with more than one warehouse: how many units are in each place, how many can still be sold, and which movements explain each number. It is an HTTP API with its own database. Lumen Supplies and its people are invented.

## Start it

You need Docker with Compose. From a clean copy, in this folder:

    docker compose up --build --detach --wait
    docker compose run --rm api python -m app.seed

The first command builds the image, creates the tables and waits until the service is ready. The second one loads invented products and two people.

Open `http://127.0.0.1:8000/docs`. In `POST /login`, send the user `marina` with the password `practice-only`. Copy the `token` of the answer to the button **Authorize**, and try `GET /products`: it answers three products, with 25 lamps.

To stop it, use `docker compose down`. The data stays. `docker compose down --volumes` also deletes the data of this practice database, and nothing brings it back.

## If it does not start

| What you see | What to do |
|---|---|
| `port is already allocated` | Something else uses the port. Set `STOCKHOUSE_PORT` or `STOCKHOUSE_DB_PORT` to a free one and start again |
| The command waits and ends with an error | `docker compose logs migrate api` shows the first part that failed |
| 401 in every request | The token lasts one hour: log in again |

## Change it

You need Python 3.12 or newer. In a virtual environment:

    python -m pip install --require-hashes --only-binary :all: -r requirements/dev.txt
    docker compose up --detach --wait database

Set `STOCKHOUSE_ENVIRONMENT` to `practice`, and `STOCKHOUSE_DATABASE_URL` to `postgresql+psycopg://stockhouse:practice-only@127.0.0.1:5433/stockhouse`. Then:

    python -m pytest

The tests use a schema of their own and never touch the data that you loaded.

## Where to look

| Question | Page |
|---|---|
| What was asked, and what was left out | [requirements.md](docs/requirements.md) |
| How to call the API | [api.md](docs/api.md) |
| Who may do what | [roles.md](docs/roles.md) |
| Something stopped working | [operation.md](docs/operation.md) |
| How to deliver a version and go back | [delivery.md](docs/delivery.md) |
| Why it was built this way | [decisions](docs/decisions/README.md) |
| What is not protected yet | [security.md](docs/security.md) |

Version 1.0 speaks HTTP only to the machine where it runs. Read [security.md](docs/security.md) before you open it to a network.
