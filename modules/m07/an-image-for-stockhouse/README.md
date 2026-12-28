# An Image for Stockhouse

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Build a small image that runs without root and contains only what the service needs

## Prerequisites

[Judging the Suite](../../m06/judging-the-suite/README.md), with milestone 0.5 in `my-stockhouse` and everything committed. This module uses Docker with Compose in its container parts. Without Docker, read the outputs shown and do the parts that run with Python: each lesson says which ones, and the last one can be finished in both ways.

## Concepts

Stockhouse works on your machine. That machine has the right Python, the packages of the tests, your notes and perhaps a file with a password. Nobody knows which of these the service really needs, until it runs without them.

An image forces the answer. It has only what you put in it, and the same image can then run in every place. These are the decisions of this project:

| Decision | Reason | Cost |
|---|---|---|
| The base is pinned by its digest, and the packages by their hashes | Two builds start from the same parts | Someone must update them on purpose |
| The packages enter before the code | They change less, so their layer is reused | None |
| The service runs as user 10001 | A defect in it does not have the powers of root | It cannot write in its own folder |
| `.dockerignore` refuses everything and then lists what may enter | A file that someone creates tomorrow stays out | A new folder of the service must be added to the list |

## Examples

First, give a name to the state of today. Lesson [Going Back a Version](../going-back/README.md) returns to it:

```bash
git tag v0.5.0
cp ../backend-capstone-study-guide/stockhouse/0.6/.dockerignore .
cp ../backend-capstone-study-guide/stockhouse/0.6/Dockerfile .
```

Open the two files. In the `Dockerfile`, this is the part with the decisions:

```text
COPY requirements/runtime.txt requirements/
RUN pip install --no-cache-dir --require-hashes --only-binary :all: -r requirements/runtime.txt

COPY alembic.ini ./
COPY migrations migrations
COPY app app

USER 10001:10001
```

The list is `runtime.txt`, not `dev.txt`: pytest stays out. Create a file `.env` with one invented line, `PASSWORD=invented`, as someone could do one day. Then build, and look inside:

```bash
docker build --tag stockhouse:0.5.0 .
docker image ls stockhouse:0.5.0
docker run --rm stockhouse:0.5.0 id -u
docker run --rm stockhouse:0.5.0 ls -A
docker run --rm stockhouse:0.5.0
```

## Expected results

Run on Linux with Docker. The size varies with the platform, and the last output is shortened:

```text
IMAGE              ID             DISK USAGE   CONTENT SIZE
stockhouse:0.5.0   4278dcb3bffe        261MB         62.6MB

10001

alembic.ini
app
migrations
requirements

RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
```

No `.env`, no `.git`, no tests and no `call.py`. The last command is not a failure of the image: it carries no address on purpose, so it refuses to start, as the service did in M00.

## Common errors

Installing `dev.txt` "because the tests need it": the shop does not run tests. Writing the address in the `Dockerfile` with `ENV`: everyone who has the image has the password. Deleting a secret in a later line: the earlier layer still has it. "Nothing works after I created a folder": it is not in `.dockerignore` or has no `COPY`.

## Safety

Look inside an image before you give it to anyone, because it cannot be taken back. Not being root reduces the damage of a defect, and does not remove the defect. A pinned base also stays with its known problems until someone updates it.

## Guided activity

Make each change alone, predict before you build, and undo it. Use the tag `stockhouse:lab`. Without Docker, write the predictions and compare.

1. A colleague replaces the last three `COPY` lines with `COPY . .`, "so that nobody forgets a folder". What does `ls -A` show? And if `.dockerignore` is also moved out of the folder?
2. Move the three `COPY` lines above the installation of the packages, and build. Add a comment to `app/rules.py`, and build again. Which layers are reused? Compare with the original order.
3. Someone asks for `python:3.13-slim`, without the digest, "to receive the corrections by itself". What do you gain and what do you lose?

At the end, delete `.env`, run `docker image rm stockhouse:lab` and commit the two files. Keep the image `stockhouse:0.5.0`. Compare with the [answer](../answers/README.md#an-image-for-stockhouse).

## Summary

The image is a list of what the service needs, and nothing else. Pin what enters, order it by how often it changes, refuse everything that is not on the list, and prove it by looking inside.

## Navigation

[Guide](../../../README.md) · [Next: Everything with One Command](../everything-with-one-command/README.md)
