# Delivery

## What a version is

One number, in `app/__init__.py`. `python tools/version.py` checks that `contract.json` and the first entry of `CHANGELOG.md` repeat it, and the release workflow checks the tag too. An image that was published never changes: a correction is a new number.

## Before a tag

1. The changelog says what changes for whoever uses or runs the service, in their words.
2. `python tools/contract.py` was read. A breaking change is written in the changelog.
3. The pull request passed the pipeline: tests, migrations and the image from a clean copy.
4. The section "Going back" below is still true for this version.

Then `git tag v1.0.0` on `main`, and `git push origin v1.0.0`. The workflow `release.yml` builds the image, starts that same image to see it answer, and only then publishes it, with the page of the release.

## Two environments

| | Practice, `compose.yaml` | Rehearsal of the shop, `compose.shop.yaml` |
|---|---|---|
| Image | Built here | A version that already exists |
| `STOCKHOUSE_ENVIRONMENT` | `practice` | Missing on purpose, so the rules are strict |
| Address of the database | A variable, with the public password | A file, outside Git |
| Port | 8000, and 5433 for the database | 8080, and the database has no port |
| Sample data | `docker compose run --rm api python -m app.seed` | Refused |

`compose.shop.yaml` reads two files. This command creates them with a new password, and refuses to replace them, because the database keeps the first one:

    python tools/new_secrets.py

## Without stopping the sales

`docker compose up` replaces the old `api` before `migrate` ends, so a refused migration leaves nobody working. When there is a new migration, run it first, while the old version still answers, and start the new version only if it ends with 0:

    docker compose run --rm migrate
    docker compose up --detach --wait

## Going back

Going back means running the previous image with the database of now. It is possible while that image understands the tables and the rows of now. `GET /ready` answers only the first half: it looks for every table and column, and never reads the rows. A row in a state that the old version does not know makes the requests that touch it answer 500.

| From | To | Possible? |
|---|---|---|
| 1.0 | 0.6 | Yes: no table changed |
| 0.6 | 0.5 | Yes: no table changed |
| 0.6 | 0.3 | It would start and work, but without a login. Do not do it |
| Migration 0003 or later | Migration 0002 | Only before the first transfer: the old table refuses that reason, and `alembic downgrade` stops |

When both versions have the same migrations, `docker compose up --detach --wait` with the previous `STOCKHOUSE_VERSION` is enough. When the newer one added a migration, the old image does not know it, and its step `migrate` stops the start. Skip that step:

    docker compose up --detach --wait --no-deps api

A migration that removes or renames something closes the way back at that moment. So it goes out in a later version, when nobody needs the old one any more. When there is no way back, the way is forward: a new version with the correction, or the copy of the database made before the migration, which loses what was recorded after it.
