# Running the First Milestone

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Run Stockhouse 0.1 and tell a live service from a service that is ready

## Prerequisites

[Preparing the Environment](../preparing-the-environment/README.md), with the nine tests passing.

## Concepts

"Is the service working?" is two questions, and Stockhouse answers each one at its own address:

- `GET /health` asks "are you alive?". The process answers by itself, without asking anyone else.
- `GET /ready` asks "can you do your work now?". The service first asks PostgreSQL, and answers 200 or 503.

The difference decides what to do. A service that is not alive must be started again. A service that is alive and not ready must be left alone while someone looks at the database. Starting it again would not bring the database back.

## Examples

In the folder `my-stockhouse`, with the environment active and the address set, start the service:

```bash
python -m uvicorn app.main:create_app --factory
```

`--factory` says that `create_app` is a function that builds the application. The terminal stays busy, so open another one in the same folder. In PowerShell, write `curl.exe` in place of `curl`:

```bash
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/ready
```

The guide also has a checker. It sends requests to your service, as a client does, and never reads your code. Use it with your own version of each milestone:

```bash
python ../backend-capstone-study-guide/practice/check.py 0.1
```

Now stop the database, leave the service running and ask again. Without Docker, do not stop your PostgreSQL. Stop the service with Ctrl+C instead, and start it with port 1 in the address, where nothing listens:

```bash
docker compose stop
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/ready
python ../backend-capstone-study-guide/practice/check.py 0.1 --database-stopped
docker compose start --wait
```

## Expected results

With the database running, `/health` and `/ready` answer 200, and the bodies are:

```text
{"status":"ok","version":"0.1.0"}
{"status":"ready"}
```

With the database stopped, `/health` still answers 200 with the same body, and `/ready` answers 503:

```text
{"status":"database unavailable"}
```

The checker reports, in this order:

```text
Milestone 0.1, database running: 0 problem(s).
Milestone 0.1, database stopped: 0 problem(s).
```

After `docker compose start`, `/ready` answers 200 again, and nobody touched the service. All this was run on Linux with Docker. CI also stops and starts the database on Ubuntu and Windows.

## Common errors

"No module named 'app'": you are not in the folder `my-stockhouse`. "Address already in use": another copy is running. Stop it, or add `--port 9000` to the command and `--url http://127.0.0.1:9000` to the checker. "No answer" from the checker: the service is not running at that address. Reading 503 from `/ready` as a defect: with the database stopped, it is the correct answer.

## Safety

Notice what the answers do not say: no address, no user, no error text of PostgreSQL. A health check is often open to anyone, so it must say only what everyone may know. The checker accepts only addresses of your own machine.

## Guided activity

A colleague says: "asking the database at every `/ready` is a waste, so I made it always answer ready". Try it in your copy. In `app/main.py`, replace the line `if is_ready(request.app.state.engine):` with `if True:`, and start the service again.

1. Write what the checker will say with the database running and with it stopped. Then run both.
2. Start the database and run the tests of the milestone. Which one fails, and how does it work without stopping your database?
3. What would you answer to your colleague?

Undo the change and compare with the [answer](../answers/README.md#running-the-first-milestone).

## Summary

Alive means that the process answers. Ready means that it can work now. Test both states of the database, because a wrong `/ready` looks perfect while everything is fine.

## Navigation

[Guide](../../../README.md) · [Previous: Preparing the Environment](../preparing-the-environment/README.md) · [Next: Your Working Rhythm](../working-rhythm/README.md)
