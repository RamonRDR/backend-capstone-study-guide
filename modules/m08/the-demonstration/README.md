# The Demonstration

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Show the service in ten minutes, with one planned failure and its explanation

## Prerequisites

[Documentation for the Next Person](../documentation-for-the-next-person/README.md), with the service running with the right address. The demonstration uses the practice database and starts by emptying it.

## Concepts

Marina does not want to see your code. She wants to know if the 12 lamps can happen again. A demonstration that visits every route answers a question that nobody asked. So begin with her sentences and choose the few actions that answer them.

- **Ten minutes**, with one idea in each. What does not fit goes to the questions.
- **One planned failure.** Marina asked for a system that "never fails", and you agreed on something else: it stops without losing anything, and it returns. Showing it is more honest than promising it.
- **A plan B** for the failure that you did not plan.

The cost is the rehearsal. Without it, you discover in front of everyone that a command had a mistake.

## Examples

Typing under pressure goes wrong, so the commands go to a file. First, let `send` repeat a request with a key. In `call.py`, add the last argument and the two lines below the one of `Authorization`:

```python
def send(method, path, body=None, token=None, key=None):

    # below the lines of the token
    if key:
        request.add_header("Idempotency-Key", key)
```

Then create `demonstrate.py`, beside it:

```python
"""The demonstration of Stockhouse, one step for each Enter. Say the sentence before you press it."""
import uuid

from call import log_in, send

NORTH = {"sku": "LAMP-E27", "warehouse": "NORTH"}
SALE, CORRECTION = NORTH | {"reason": "sale"}, NORTH | {"reason": "correction", "quantity": -1}
HISTORY = "/products/LAMP-E27/movements?limit=3"
ana, marina, key = log_in("ana"), log_in("marina"), uuid.uuid4().hex
STEPS = [
    ("How many lamps are in each place?", ana, "/products/LAMP-E27/balances", None),
    ("Ana sells 10", ana, "/movements", SALE | {"quantity": 10}),
    ("Why is the number 15?", marina, HISTORY, None),
    ("Ana sets 10 aside", ana, "/reservations", NORTH | {"quantity": 10, "reference": "ORDER-7"}),
    ("Ana tries to sell 6", ana, "/movements", SALE | {"quantity": 6}),
    ("Ana tries to correct", ana, "/movements", CORRECTION),
    ("Marina corrects", marina, "/movements", CORRECTION),
    ("STOP THE DATABASE. Ana sells 1", ana, "/movements", SALE | {"quantity": 1}, key),
    ("START THE DATABASE. The same sale", ana, "/movements", SALE | {"quantity": 1}, key),
    ("And the same sale once more", ana, "/movements", SALE | {"quantity": 1}, key),
    ("Every number has an explanation", marina, HISTORY, None),
]
for sentence, token, path, body, *repeated in STEPS:
    input(f"\n{sentence} ")
    print(*send("POST" if body else "GET", path, body, token, *repeated))
```

Start from the known numbers and rehearse. The first command empties the practice database:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python demonstrate.py
```

At the step "STOP THE DATABASE", run the first line in another terminal, and the second one at the next step:

```bash
docker compose stop database
docker compose up --detach --wait database
```

Without Docker, stop your PostgreSQL only if nothing else uses it. If something does, start a second copy of the service with port 1 in the address and `--port 8001`, show its `/ready`, and say aloud that the return was not shown.

## Expected results

The part of the failure, on Linux with PostgreSQL 17 in Docker. Nobody touched the service:

```text
STOP THE DATABASE. Ana sells 1
503 {"type":"/problems/unavailable","title":"The service cannot work now","status":503,"detail":"Nothing was changed. Try again later."} ca7cb5838cd37bea

START THE DATABASE. The same sale
201 {"id":10,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":13} e729c6e28bc13498

And the same sale once more
201 {"id":10,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":13} 5edee03fc9460a1f
```

What you say: "The service told Ana that nothing had changed. When the database returned, she pressed the button again and the sale entered. She pressed it once more, by mistake, and there is still only one sale". The two last answers have the same movement, 10, and different request numbers.

## Common errors

Using the data of the last rehearsal: North starts with 13 lamps, and every sentence is wrong. A fixed key in the file: the second rehearsal receives the saved answer of the first. Asking "any questions?" at minute 14. Repairing something live: the audience watches your back for five minutes. Hiding what is missing until someone asks.

## Safety

Whatever is on the screen may be photographed. Show only invented data, close the other windows and never open the file with the settings. `start-again.sql` deletes every movement: run it only in the practice database, and look at the address first.

## Guided activity

1. Write `docs/demonstration.md`: for each minute, what the person learns and which step shows it. Begin with one sentence for Marina that has no technical word. Include what is not there, and when you will look at it again.
2. On the day, Marina has only five minutes. Which steps leave, and which never do?
3. Answer in at most two sentences each, without a promise that you cannot keep: "So now it never fails?", "Can I see this on my phone?" and "And if the computer breaks tonight?"
4. Decide what you do if the service does not start on the day. Then give the demonstration to someone, or record yourself, with a clock. Write the real time of each part.

Compare with the [answer](../answers/README.md#the-demonstration).

## Summary

Answer the questions of the client, one for each minute. Rehearse from the known data, show one failure that you control, say what is missing, and have a plan for the failure that you do not control.

## Navigation

[Guide](../../../README.md) · [Previous: Documentation for the Next Person](../documentation-for-the-next-person/README.md) · [Next: Review with a Rubric](../review-with-a-rubric/README.md)
