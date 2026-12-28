# Configuration per Environment

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Run the same image in two environments and stop it when a setting is missing

## Prerequisites

[Everything with One Command](../everything-with-one-command/README.md), with everything committed and the environment active. The settings and the activity need only Python. The rehearsal of the shop needs Docker: without it, read its output.

## Concepts

Your practice uses a public password and two sample people whose password is also public. They are good here. In the shop, either of them would open the stock to anyone who read your repository.

Two images, one for each place, would not help: what you tested would not be what runs. So the image is one, and the settings change. The question is what happens on the day that someone **forgets** a setting:

| Design | Someone forgets | Result |
|---|---|---|
| A setting turns the protection on in the shop | The shop is open | Nobody notices |
| A setting turns the protection off for practice | The practice does not start | A message says what to do |

Choose the second one: the strict side is the default. The cost is one more variable for everyone who practices. The address, which carries a password, may also come from a file, because the variables of a container appear in `docker inspect`.

## Examples

Copy the tests and see them fail. Your test about the spaces, from M00, was at the end of this file: put it back.

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/tests/test_settings.py tests/
python -m pytest -q tests/test_settings.py
```

In `app/settings.py`, bring from the milestone the constants, `import Path` and the function `read_address`, and keep your `.strip()` in it, after `environment.get(DATABASE_URL, "")`. Then type the decision:

```python
# In Settings, below database_url:
    practice: bool = False


# The body of load_settings:
    kind = environment.get(ENVIRONMENT, SHOP)
    if kind not in (PRACTICE, SHOP):
        raise RuntimeError(f"{ENVIRONMENT} must be {PRACTICE} or {SHOP}")
    url = read_address(environment)
    if not url.startswith(PREFIX):
        raise RuntimeError(f"{DATABASE_URL} must be set and start with {PREFIX}")
    if kind == SHOP and PUBLIC_PASSWORD in url:
        raise RuntimeError(f"The password in {DATABASE_URL} is public. Choose another one, "
                           f"or set {ENVIRONMENT}={PRACTICE} on your own machine")
    return Settings(database_url=url, practice=kind == PRACTICE)
```

The sample data must refuse the shop too. Copy the rest, and run the seed:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/app/seed.py app/
cp ../backend-capstone-study-guide/stockhouse/0.6/.gitignore .
cp ../backend-capstone-study-guide/stockhouse/0.6/compose.shop.yaml .
cp ../backend-capstone-study-guide/stockhouse/0.6/tools/new_secrets.py tools/
python -m app.seed
```

It stops: you are the first person who forgot. From now on, each terminal needs this variable beside the address. In Bash:

```bash
export STOCKHOUSE_ENVIRONMENT=practice
```

In PowerShell:

```powershell
$env:STOCKHOUSE_ENVIRONMENT = "practice"
```

Run all the tests. Then rehearse the shop with the image that you already have, called `dev`. In Bash, first run `export STOCKHOUSE_VERSION=dev`, and in PowerShell `$env:STOCKHOUSE_VERSION = "dev"`:

```bash
docker compose up --build --detach --wait
python tools/new_secrets.py
docker compose --file compose.shop.yaml up --detach --wait
docker inspect stockhouse-api-1 stockhouse-shop-api-1 --format "{{.Image}} {{.Config.Env}}"
docker compose --file compose.shop.yaml exec api python -m app.seed
```

## Expected results

Run on Linux with Docker. The error of the seed, and the two containers, shortened:

```text
RuntimeError: The password in STOCKHOUSE_DATABASE_URL is public. Choose another one, or set STOCKHOUSE_ENVIRONMENT=practice on your own machine

sha256:e19ef98e274d... [STOCKHOUSE_DATABASE_URL=postgresql+psycopg://stockhouse:practice-only@database:5432/stockhouse STOCKHOUSE_ENVIRONMENT=practice ...]
sha256:e19ef98e274d... [STOCKHOUSE_DATABASE_URL_FILE=/run/secrets/database_url ...]

The sample people have a public password. Load them only with STOCKHOUSE_ENVIRONMENT=practice.
```

The image is the same in both lines. In the shop, `docker inspect` shows where the secret is, and not the secret. The shop answers on port 8080.

## Common errors

Setting `practice` in the shop "because the message said so": the message says **on your own machine**. Writing `if kind != "production"`: a typing mistake then becomes the open side. "Permission denied" on Linux: the files of `secrets` must be readable by the user 10001 of the container. Showing the address in the error: it has the password.

## Safety

Check that `git status` does not list `secrets`. The file protects from Git and from `docker inspect`, and not from someone who controls the machine or can run commands in the container. This is a rehearsal: it speaks HTTP, only to your machine.

## Guided activity

1. For each line, predict: does the service start, or which setting does the message name? `PUBLIC` is an address with `practice-only`, and `OTHER` has another password. Save it as `try_settings.py` and run it.

```python
from app.settings import load_settings

PUBLIC = "postgresql+psycopg://stockhouse:practice-only@localhost/stockhouse"
OTHER = "postgresql+psycopg://stockhouse:k7Vq-example@localhost/stockhouse"

for number, environment in enumerate([
    {"STOCKHOUSE_DATABASE_URL": PUBLIC, "STOCKHOUSE_ENVIRONMENT": "practice"},
    {"STOCKHOUSE_DATABASE_URL": PUBLIC},
    {"STOCKHOUSE_DATABASE_URL": OTHER},
    {"STOCKHOUSE_DATABASE_URL": OTHER, "STOCKHOUSE_ENVIRONMENT": "production"},
    {"STOCKHOUSE_DATABASE_URL": OTHER, "STOCKHOUSE_DATABASE_URL_FILE": "secrets/database_url"},
    {"STOCKHOUSE_DATABASE_URL": OTHER.replace("k7Vq-example", "123456")},
], start=1):
    try:
        print(number, "starts:", load_settings(environment))
    except RuntimeError as error:
        print(number, "stops:", error)
```

2. Which of the results is uncomfortable, and what would you do about it?
3. The shop is running. Someone deletes the folder `secrets` and runs `new_secrets.py` again. Predict what happens at the next start, and why the tool refuses to replace the files. With Docker, run `docker compose --file compose.shop.yaml down` and try it.
4. Write decision 0009 in your own words, and in `docs/security.md` move the line of the sample people from open to protected.

Remove the rehearsal with `docker compose --file compose.shop.yaml down --volumes`, delete `secrets` and `try_settings.py`, and commit. Take `STOCKHOUSE_VERSION` out of the terminal too, or it will win over every `.env`: `unset STOCKHOUSE_VERSION` in Bash, `Remove-Item Env:STOCKHOUSE_VERSION` in PowerShell. Compare with the [answer](../answers/README.md#configuration-per-environment).

## Summary

One image, different settings. Decide what happens when someone forgets, choose the strict side, stop at the start and name the setting without showing its value.

## Navigation

[Guide](../../../README.md) · [Previous: Everything with One Command](../everything-with-one-command/README.md) · [Next: When to Migrate](../when-to-migrate/README.md)
