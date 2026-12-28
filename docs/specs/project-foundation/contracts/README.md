# Preliminary contracts

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Version 0.1.0. No integration is active.

## Curriculum manifest

The [manifest](../../../../curriculum/manifest.json) is the planned inventory, checked against its [schema](../../../../schemas/curriculum-manifest.schema.json).

- Entry IDs follow `mNN.semantic-slug` and do not change with titles or translations.
- Order is the navigation order. Prerequisites only point to earlier modules and entries, so cycles are impossible.
- Titles and objectives exist in `en`, `pt-BR` and `es`, with the same number of objectives.
- A planned path must not exist yet. A published entry needs its three files, and a published lesson also needs the fixed section structure.

## Reference

Twelve categories with 100 entries in total. Each entry has a heading that is unique in the whole reference, its purpose, a syntax block, an example block, a caution, the lesson that teaches it and an official page. The headings and the code are the same in the three languages. `tests/test_reference.py` checks this.

## Stockhouse

[Stockhouse](../../../../stockhouse/0.1/app/main.py) 0.1 reads `STOCKHOUSE_DATABASE_URL`, which must start with `postgresql+psycopg://`; without it the service does not start, and the error never shows the value. `GET /health` returns 200 and the version while the process is alive. `GET /ready` returns 200 when PostgreSQL answers and 503 when it does not, and recovers without a restart. The version has one source, `app/__init__.py`, and begins with the name of the milestone folder. Later milestones extend this contract.

[Stockhouse 0.2](../../../../stockhouse/0.2/app/main.py) keeps the same operations. `GET /ready` now also asks for every table and column that the version uses: it answers 503 with `database not migrated` when one is missing, and with `database unavailable` when PostgreSQL does not answer. Migrations run as a separate step, `python -m alembic upgrade head`, and `python -m app.seed` loads the sample data and can run again. Readiness does not prove that the version can write.

[Stockhouse 0.3](../../../../stockhouse/0.3/docs/api.md) adds the operations of the stock. Every change of a balance locks its row, asks the rules and writes its movement in the same transaction. Every refusal is `application/problem+json`. The optional header `Idempotency-Key` makes a movement, a transfer or a reservation safe to repeat.

[Stockhouse 0.4](../../../../stockhouse/0.4/docs/roles.md) asks for a token in every operation, except `GET /health`, `GET /ready` and `POST /login`. Only a manager corrects the stock and adds products or warehouses. The sample people have a public password and exist only for practice. The [open risks](../../../../stockhouse/0.4/docs/security.md) are part of the contract: this version is not ready for a network.

[Stockhouse 0.5](../../../../stockhouse/0.5/docs/testing.md) has the same behavior. `contract.json` is the promise of the API, and `tools/contract.py` finds what would break a client. `tools/judge.py` plants the defects of `tools/defects.json` in copies, and the suite must notice each one.

[Stockhouse 0.6](../../../../stockhouse/0.6/docs/delivery.md) has the same API. `compose.yaml` starts everything from a clean copy, and `compose.shop.yaml` runs an existing image with strict rules, which are the default: the public password works only with `STOCKHOUSE_ENVIRONMENT=practice`. The address may come from the file named in `STOCKHOUSE_DATABASE_URL_FILE`. `tools/version.py` refuses a version, a changelog, a contract and a tag that disagree. The workflows are for the repository of the learner and never run in this one.

[Stockhouse 1.0](../../../../stockhouse/1.0/docs/operation.md) adds one line of JSON for each request and the header `X-Request-ID`, always chosen by the service. An unexpected error answers 500 with the same number. What is missing is in the [closing page](../../../../stockhouse/1.0/docs/closing.md): this version is not ready for a network.

## Practice

[`practice/check.py`](../../../../practice/check.py) checks a running service from the outside, as a client does. It takes the milestone, the address and the state of the database, sends requests only to the learner's own machine, prints each problem and ends with 1 when there is any. It never reads or runs the learner's code. [`practice/defects/`](../../../../practice/defects/0.1.json) has one file per milestone with planted defects and the exact problems that each one must cause. `scripts/project_smoke.py` proves both in CI. A new milestone brings its check and its defects.

## Projects and assessments

[`practice/exercise.py`](../../../../practice/exercise.py) starts a project or a challenge in a new folder and checks it. It copies the work, runs the fixed tests of the exercise in a schema of its own, and never changes the folder of the learner. When the exercise asks for tests, it also plants defects and expects the tests of the learner to notice them. It runs the code of that folder, so use it only with your own work.

Each `exercise.json` names the milestone, the problems of the start and the planted defects, with the tests that must fail. [`scripts/practice_contract.py`](../../../../scripts/practice_contract.py) proves all of it. Files that are wrong on purpose say so in their first lines. [`scripts/projects.py`](../../../../scripts/projects.py) compares the pages of the projects with the files.

The files of [`assessments`](../../../../assessments/quizzes.json) are the source of `quizzes`, `challenges` and `interviews`. Nobody edits these pages by hand: `python -m scripts.assessments --write` creates them, and CI refuses a page that differs. Each record has an ID that does not change and at least one lesson.

## Learning Hub

A site uses one approved commit, with a lock that it keeps itself. The [contract](../../../../integration/contract.json) lists the data files and the frozen paths, the [handoff page](../../../learning-hub/handoff.md) has the rules, and the [reference consumer](../../../../scripts/consumer.py) applies them. CI checks that it refuses each invalid case.
