# Proof on a Clean Machine

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Follow your own instructions in an empty folder and fix every missing step

## Prerequisites

[Going Back a Version](../going-back/README.md), with the database back in 0004, `0005_lab.py` deleted and everything committed. Docker is optional here: choose the way that the README of your project will promise.

## Concepts

"It works on my machine" is true, and it is the problem. During seven modules, your machine received variables, packages, a database with data and small repairs that you no longer remember. Each one can hide a step that is missing in your instructions:

| What hides it | How to take it away |
|---|---|
| Files that were never committed | A clone, not a copy of the folder |
| Variables of the terminal | A new terminal |
| The active environment, with its packages | A new `.venv`, or only the image |
| Tables and people that already exist | An empty database |
| What you know | Do only what is written |

The last one is the hardest. When your hand does something that the page does not say, stop: that is the finding. A real second machine, or another person, is a stronger proof. This one costs ten minutes, and you can repeat it before each delivery.

## Examples

This is a first `README.md`, short and wrong in a normal way:

```markdown
# Stockhouse

The stock of a company with more than one warehouse. Lumen Supplies and its people are invented.

    docker compose up --build --detach --wait

Open http://127.0.0.1:8000/docs and log in as marina, with the password practice-only.
```

It was committed, and followed in a new terminal, in a clone. The project got its own name in a `.env`, as in [Everything with One Command](../everything-with-one-command/README.md):

```text
COMPOSE_PROJECT_NAME=stockhouse-clean
STOCKHOUSE_VERSION=clean
```

## Expected results

Everything started, and then the login refused. This was run on Linux with Docker, and `call.py` made the request:

```text
 Container stockhouse-clean-api-1 Healthy
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"The user or the password is wrong."}
```

The missing step is `docker compose run --rm api python -m app.seed`. On the machine of the author, marina existed since M05, so the page looked right. Without the name in `.env`, the clone would have used the same volume as `my-stockhouse`, marina included, and the test would have passed. A clean copy with an old database is not clean.

## Common errors

Copying the folder in place of cloning: the files without commit come too. Repairing the clone: the repair is lost with it, so write it in the project and clone again. Writing "configure the environment": a step says what to type and what appears. Testing only until the first screen: go until the first useful answer.

## Safety

The README has the public password on purpose. Say beside it that it is for practice and that the ports are open only to this machine. Before each `down --volumes`, read which folder you are in: the clean copy and your project have the same command.

## Guided activity

1. Write your `README.md`: what it is in two sentences, what must be installed, how to start, how to see the first useful answer, how to run the tests and how to stop. Write it from memory, and commit.
2. Stop your service, to free the port 8000, and also your database if you use Docker: `docker compose stop`. Open a **new terminal** in the parent folder:

```bash
git clone my-stockhouse stockhouse-clean
cd stockhouse-clean
```

With Docker, create the `.env` of the example. Without it, create an empty database as the administrator, with `CREATE DATABASE stockhouse_clean OWNER stockhouse;`, and use its name in the address.

3. Follow only what is written. For each stop, fill one line: step, what I expected, what happened, what was missing. Correct the README in `my-stockhouse`, commit, delete the clone with its database, and begin again until there is no stop.
4. With the clean copy running and its sample data loaded, check the milestone from outside. Then remove the copy and, in `my-stockhouse`, with your own database started, run the rest. The checker records one product called `CHECK-` and a random code each time:

```bash
python ../backend-capstone-study-guide/practice/check.py 0.6
```

```bash
python -m pytest -q
python tools/judge.py
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.6/app app
```

5. Update the table of `docs/testing.md` with what this module proves. If everything is green, create the tag. Publishing it is your choice, and nothing here needs it:

```bash
python tools/version.py v0.6.0
git tag -a v0.6.0 -m "Stockhouse 0.6.0"
```

Compare with the [answer](../answers/README.md#proof-on-a-clean-machine).

## Summary

Instructions are code that runs in a person, and they need a test too. A clone, a new terminal and an empty database show what your machine was hiding. Your Stockhouse is now at milestone 0.6.

## Navigation

[Guide](../../../README.md) · [Previous: Going Back a Version](../going-back/README.md)
