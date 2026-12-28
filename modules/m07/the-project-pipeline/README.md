# The Project Pipeline

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Build a pipeline that tests, checks the migration and builds the image on every pull request

## Prerequisites

[When to Migrate](../when-to-migrate/README.md), with everything committed and all the tests passing. No GitHub account is needed. The steps of the first job run with Python, and those of the image need Docker.

## Concepts

You already have good checks. They run when you remember, on the machine that has everything, with files that you may have forgotten to commit. A pipeline runs the same commands, on every change, on a machine that has only what is in the repository.

So do not start from the tool. Start from the sentence "this change may enter `main`", and ask what must be proven:

| Order | Proof | Command |
|---:|---|---|
| 1 | The locked packages install | `pip install --require-hashes` |
| 2 | The migrations create what the models describe | `alembic upgrade head`, `alembic check` |
| 3 | The rules, the contract and the rows of older versions survive | `pytest`, with a real PostgreSQL |
| 4 | The image starts from a clean copy, and not as root | `docker compose up --build --detach --wait` |

The order follows the reader of a red result. A wrong migration would also break many tests, so it comes before them and gives one clear name. The image comes last, because it is the slowest to explain. The price of each step is paid at every change, so a step enters only if its failure would stop the merge.

## Examples

Copy the workflow. It has a step that needs a tool of the next lesson, so delete these two lines for now:

```bash
mkdir .github
mkdir .github/workflows
cp ../backend-capstone-study-guide/stockhouse/0.6/.github/workflows/pipeline.yml .github/workflows/
```

```diff
-      - name: The version is the same everywhere
-        run: python tools/version.py
```

Read the rest and find three protections: `permissions: contents: read`, the actions pinned by their full commit, and `persist-credentials: false`. A change proposed by someone else runs its own code there, so the machine must have nothing to steal.

Commit. Now be the pipeline: a clean copy, and the same commands in the same order. Use a `.env` like the one of [Everything with One Command](../everything-with-one-command/README.md), and the environment that is already active:

```bash
git clone . ../stockhouse-clean
cd ../stockhouse-clean
python -m alembic upgrade head
python -m alembic check
python -m pytest -q
docker compose up --build --detach --wait
docker compose exec -T api id -u
```

## Expected results

Run on Linux with PostgreSQL 17 in Docker, shortened. The number of tests depends on the ones that you added:

```text
No new upgrade operations detected.
182 passed in 15.34s
 Container stockhouse-clean-api-1 Healthy
10001
```

The workflow file was checked with the program actionlint, and its steps were run one by one, as here. The repository of this guide never starts it on GitHub: it is made for yours. If you publish `my-stockhouse`, it runs at each pull request. [GitHub's documentation](https://docs.github.com/en/billing/concepts/product-billing/github-actions) says that standard runners are free for public repositories, and that private ones have a monthly quota. Publishing is your choice, and nothing here depends on it.

## Common errors

Commands that exist only in the pipeline: when one fails, nobody can repeat it at home. A step with "continue on error": it is red and says nothing. One job called "CI" that does everything: the name does not say what broke. Repeating a red run until it is green: read the first failure instead.

## Safety

The pipeline uses only the public practice password, with a database that lives a few minutes. Never give it the secrets of the shop to "test better". Its log can be read by everyone who sees the repository.

## Guided activity

In `stockhouse-clean`, make each change alone. Predict **the first step that becomes red**, or that none does. Then run the steps and undo the change with `git restore .`.

1. Someone added `unit: Mapped[str | None] = mapped_column(String(20))` to `Product`, in `app/models.py`. The migration exists too, and on that person's machine everything passes. There, `git status` shows `?? migrations/versions/0005_product_unit.py`.
2. `import httpx2` at the top of `app/errors.py`, because the package is installed.
3. The line `USER` disappears from the `Dockerfile`.
4. In `list_products`, in `app/catalog.py`, a first line `__import__("time").sleep(0.5)`.

5. `tools/judge.py` is not in the workflow. Measure it in your project, and decide: at every change, before a delivery, or never? Write the reason in `docs/testing.md`.

Remove the clean copy as before. Compare with the [answer](../answers/README.md#the-project-pipeline). For a first pipeline, step by step, see [the pipeline lab](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/ci-cd/10-integrated-quality-pipeline-lab/README.md).

## Summary

A pipeline is a list of proofs, in the order that explains a failure best. It runs the commands that you can run at home, on a copy that has only the repository. What is not on the list is not proven.

## Navigation

[Guide](../../../README.md) · [Previous: When to Migrate](../when-to-migrate/README.md) · [Next: From Commit to Version](../from-commit-to-version/README.md)
