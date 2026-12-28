# Closing Version 1.0.0

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Compare the delivery with the first plan and say what is missing, with reasons

## Prerequisites

[Review with a Rubric](../review-with-a-rubric/README.md), with the small changes of the review done and committed.

## Concepts

A project without an end is "almost ready" for months. Closing it is a decision, and it has three parts: compare what was asked with what was delivered, say what is missing, and fix the version.

The comparison uses the list of [Writing Requirements](../../m01/requirements/README.md), line by line, and "yes" needs a proof that someone can run. "Partly" is a good word when it is true.

What is missing receives three columns: who feels it, why it is missing, and before what it must exist. "Future work" has none of them, so it hides the problem.

The number 1.0.0 does not mean "perfect". In [semantic versioning](https://semver.org/), before it anything may change, and it defines the public API. From here on, a client may trust the contract, and a breaking change goes to `/v2`. That promise is the cost of the number.

## Examples

Three lines of the comparison, as they are for the Stockhouse of this guide:

| ID | Asked | Delivered | Proof |
|---|---|---|---|
| R3 | Never let a balance go below zero | Yes | `test_rules.py`, `test_stock.py` |
| Q1 | 20 withdrawals at the same time, 5 units, exactly 5 succeed | Yes | `test_simultaneous.py` |
| Q3 | Someone new starts the service in 15 minutes | Partly | The author followed the README on a clean copy. Nobody new has tried it |

Now the version. In `app/__init__.py`, write `1.0.0`. Change the first line of `app/main.py`, copy the Compose file whose example still names 0.6, and ask the tools what disagrees:

```python
"""Stockhouse 1.0: the stock of Lumen Supplies, with logs that follow each request."""
```

```bash
cp ../backend-capstone-study-guide/stockhouse/1.0/compose.shop.yaml .
python tools/version.py
python tools/contract.py
```

## Expected results

Run on Linux with PostgreSQL 17 in Docker:

```text
app/__init__.py says 1.0.0, and contract.json says 0.6.0
app/__init__.py says 1.0.0, and the first entry of CHANGELOG.md says 0.6.0
0 breaking change(s).
```

No operation changed since 0.6, so `python tools/contract.py save` is safe, and `git diff contract.json` shows one line:

```diff
-    "version": "0.6.0"
+    "version": "1.0.0"
```

This also shows a limit. `X-Request-ID` is new, clients may start to depend on it, and this file does not know it. Its promise lives only in the text of `docs/api.md` and in a test.

## Common errors

Adding "just one more thing" while closing: it enters without a review, on the worst day. Erasing the first plan to make it equal to the result: the differences are what you learned. Writing "yes" beside a requirement that nobody tried. Correcting something in 1.0.0 after it was delivered: the correction is 1.0.1.

## Safety

1.0.0 is not permission to open the service to a network. There is no HTTPS and no limit of wrong logins, and both must exist before another machine connects. Write this where the client reads it, and not only in `docs/security.md`.

## Guided activity

1. Write `docs/closing.md` from your own `docs/requirements.md` and `docs/plan.md`, with four parts: every requirement with its proof, what changed from the first plan and why, what is missing, and what you would do in another way.
2. Write the entry of 1.0.0 in `CHANGELOG.md`, as the first one, with the heading in the format of the others. Decide what enters by asking who reads it: someone who uses the service or takes care of it. Update `docs/api.md`, `docs/security.md`, `docs/testing.md` and the table of going back in `docs/delivery.md`.
3. Restart the service, with the database migrated and the sample data, and run the final checks. The checker records one product `CHECK-` each time:

```bash
python tools/version.py v1.0.0
python -m pytest -q
python tools/judge.py
python ../backend-capstone-study-guide/practice/check.py 1.0
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/1.0/app app
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/1.0/tests tests
```

4. Commit. The tag `v1.0.0`, a public repository and a published image are your choice, as in [From Commit to Version](../../m07/from-commit-to-version/README.md), and the project is complete without them. Then find the sentence that you wrote in [What a Capstone Is](../../m00/what-is-a-capstone/README.md), about what your project should prove. Does it? Write the answer in three sentences: what it proves, how someone can check it, and what it does not prove.

Compare with the [answer](../answers/README.md#closing-version-100).

## Summary

Closing is comparing, admitting and fixing the number. Every requirement has a proof or an honest "partly", every missing item has a moment, and 1.0.0 is a promise about the contract. Your Stockhouse is now at 1.0.

## Navigation

[Guide](../../../README.md) · [Previous: Review with a Rubric](../review-with-a-rubric/README.md)
