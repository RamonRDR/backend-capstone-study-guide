# Contributing

[English](CONTRIBUTING.md) · [Português](docs/localized/CONTRIBUTING.pt-BR.md) · [Español](docs/localized/CONTRIBUTING.es.md)

Each PR follows the same gates: approved scope, verified baseline, focused branch, implementation with tests, Actions logs read on the exact HEAD, Codex Review on the exact HEAD, findings fixed and revalidated, a separate final audit, explicit squash authorization and a check of `main` after the merge. No direct push to `main`, auto-merge, bypass, force push or unresolved review thread. A green check is not permission, and checks are never disabled to merge. Commits use Conventional Commits in English and the maintainer's noreply address.

A PR may bring together the modules of one sprint, with at least one commit per module. Contributors may write in parallel, each in a separate folder; one integrator changes the shared files, reviews the whole and answers for the PR.

## Checks

You need Python 3.12 and Git. These use only the standard library:

```bash
python scripts/validate.py
python -m scripts.validate_curriculum
python -m scripts.presentation
python -m scripts.validate_assets
python -m unittest discover -s tests -v
```

To test and run Stockhouse, install the locked packages in a virtual environment and choose where PostgreSQL comes from: `compose` uses Docker, and `native` uses the PostgreSQL installed on your machine (set `PGBIN` to its `bin` folder if it is not found).

```bash
python -m pip install --require-hashes -r stockhouse/requirements/dev.txt
python -m scripts.project_smoke compose
```

The same command proves the checker of the milestones, `practice/check.py`, against the defects of `practice/defects`.

The projects of M09 and the challenges of M11 live in `practice/m09` and `practice/m11`, each with a start, an answer, fixed tests and planted defects. The pages of the quizzes, challenges and interviews come from the files of `assessments`: edit those files and create the pages again. With `STOCKHOUSE_DATABASE_URL` and `STOCKHOUSE_ENVIRONMENT=practice`, prove one exercise and the quizzes that have a check:

```bash
python -m scripts.practice_contract m09/supplier-registry
python -m scripts.assessments --write
python -m scripts.assessments --run
```
