# Delivery

## What a version is

One number, in `app/__init__.py`. `python tools/version.py` checks that `contract.json` and the first entry of `CHANGELOG.md` repeat it, and the release workflow checks the tag too. An image that was published never changes: a correction is a new number.

## Before a tag

1. The changelog says what changes for whoever uses or runs the service, in their words.
2. `python tools/contract.py` was read. A breaking change is written in the changelog.
3. The pull request passed the pipeline: tests, migrations and the image from a clean copy.
4. The section "Going back" below is still true for this version.

Then `git tag v1.0.0` on `main`, and `git push origin v1.0.0`. The workflow `release.yml` publishes the image and the page of the release.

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

## Going back

Going back means running the previous image with the database of now. It is possible while that image finds every table and column that it uses. `GET /ready` answers exactly this question.

| From | To | Possible? |
|---|---|---|
| 1.0 | 0.6 | Yes: no table changed |
| 0.6 | 0.5 | Yes: no table changed |
| 0.6 | 0.3 | It would start and work, but without a login. Do not do it |
| Migration 0003 or later | Migration 0002 | Only before the first transfer: the old table refuses that reason, and `alembic downgrade` stops |

A migration that removes or renames something closes the way back at that moment. So it goes out in a later version, when nobody needs the old one any more. When there is no way back, the way is forward: a new version with the correction, or the copy of the database made before the migration, which loses what was recorded after it.
