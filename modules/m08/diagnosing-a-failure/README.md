# Diagnosing a Failure

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Find the layer that failed with evidence before changing any code

## Prerequisites

[Logs That Answer Questions](../logs-that-answer-questions/README.md), with everything committed and the service writing to `../service.log`.

## Concepts

"The system is down" is what a person feels. It may be six different things, and each one is repaired in another place. If you open the code first, you will find something to change, because there always is, and the failure stays.

Ask one question for each layer, from the outside in, and stop at the first bad answer:

| Layer | Question | Evidence |
|---|---|---|
| 1. Process | Is it alive, and is it the version that I think? | `GET /health` |
| 2. Readiness | Can it work now? | `GET /ready` |
| 3. Database | Why does it not answer? | The field `reason` in the line `database unavailable` |
| 4. Migration | Does it have the tables of this version? | `database not migrated` in `/ready` |
| 5. Request | Did the service fail, or did it refuse? | The status of the line with the number |
| 6. Rule | Is the refusal, or the number, right? | The history, and the acceptance examples |

Each question costs seconds. Write the evidence down before you change anything: a restart may hide the failure and its cause together.

## Examples

Two failures that look the same to Ana. Stop the service, set an address with a wrong password and start it again. In Bash and in PowerShell, with your own port:

```bash
export STOCKHOUSE_DATABASE_URL="postgresql+psycopg://stockhouse:wrong@127.0.0.1:5433/stockhouse"
```

```powershell
$env:STOCKHOUSE_DATABASE_URL = "postgresql+psycopg://stockhouse:wrong@127.0.0.1:5433/stockhouse"
```

From the other terminal, ask the layers and try to log in:

```bash
python call.py nobody GET /health
python call.py nobody GET /ready
python call.py nobody POST /login username=ana password=practice-only
```

Then do it again with the right password and port 1, where nothing listens. This is what a stopped database looks like, and it works without Docker.

## Expected results

The three answers were the same both times, except for the numbers of the requests. Run on Linux with PostgreSQL 17 in Docker:

```text
200 {"status":"ok","version":"0.6.0"} 4f1e7aa15159c824
503 {"status":"database unavailable"} 19fc55f9422fcb54
503 {"type":"/problems/unavailable","title":"The service cannot work now","status":503,"detail":"Nothing was changed. Try again later."} 43a41db0e18dd67a
```

The log separates them. This is the field `reason` of the first run and of the second one:

```text
connection failed: connection to server at "127.0.0.1", port 5433 failed: FATAL:  password authentication failed for user "stockhouse"
connection failed: connection to server at "127.0.0.1", port 1 failed: Connection refused
```

In the first case the database is alive and says no, so restarting it does nothing: the setting is wrong. In the second one nobody answers, so look at the database or at the port. The client receives none of this, because it could do nothing with it. Set the right address again before you continue.

## Common errors

Changing two things at once: if it works, you do not know why. Reading only the last line of the log: look for the first one that is wrong. Trusting `/health` alone: it is alive with a wrong password. Seeing no failure with the wrong password: some installed PostgreSQL accept local connections without checking it, so use port 1. Finding no `reason`: `/ready` writes only its status, so send a request that needs the database too.

## Safety

Look with commands that only read. During a failure, a `DELETE` or a `downgrade` typed in a hurry does more damage than the failure. And before you paste a log in an issue, read it: `reason` has the address of the server and the name of its user.

## Guided activity

Three complaints arrive. For each one, make the failure, walk through the layers and write three lines: the evidence, the layer, and the first thing that you would do. Predict before you look.

1. "Nobody can log in, and the screen says that the service failed." Add this text to the end of the right address, start the service and try the login. It points to a schema that does not exist, and your data stays untouched:

```text
?options=-csearch_path%3Dnowhere
```

2. "We have 65 cables, a customer wants all of them, and the system says no." With the right address, change `-change > available` to `-change >= available` in `app/rules.py`. Restart, and sell as many cables as `GET /products/CABLE-10/balances` says that are available.
3. "The history of the switches does not open. The one of the lamps does." In the function `page` of `app/catalog.py`, delete ` if len(rows) > limit else None`. Restart, and read `GET /products/SWITCH-1/movements` and the one of `LAMP-E27`.

Undo the changes with `git restore app`, and compare with the [answer](../answers/README.md#diagnosing-a-failure).

## Summary

Process, readiness, database, migration, request, rule. One question for each, evidence in writing, and the code only when the evidence points to it.

## Navigation

[Guide](../../../README.md) · [Previous: Logs That Answer Questions](../logs-that-answer-questions/README.md) · [Next: From an Issue to a Fix](../from-issue-to-fix/README.md)
