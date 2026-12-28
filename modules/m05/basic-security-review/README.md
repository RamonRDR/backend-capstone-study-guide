# Basic Security Review

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Review the service with a short list and order what you find by risk

## Prerequisites

[Recording Who Did It](../who-did-it/README.md), with Ana active again, everything committed and the service running.

## Concepts

You closed the holes that you knew. A review looks for the others, and for the ones that you left on purpose. It does not make the service "secure". It says what is protected, what is not, and what must happen before each open item becomes a problem.

Nobody reads a list of a hundred items. Ask two questions for each thing of value: what would someone gain, and what stops them today? "Today" matters. "We will add HTTPS" stops nobody.

Then order by risk, which is the chance together with the loss, as in the plan of M01. The chance depends on where the service is. On your machine, nobody guesses passwords. On the network of the shop, someone can. So an open item needs a moment more than a date: "before anyone outside the shop reaches the service".

## Examples

One item from start to end. What would someone gain by guessing the password of marina? The right to correct any number. What stops them today? Each guess costs time. How much? Measure it, on your own service. Save this as `guesses.py`:

```python
"""Wrong logins against your own service, and how long a small request waits meanwhile."""
import time
from concurrent.futures import ThreadPoolExecutor

from call import log_in, send

token = log_in("ana")


def guess(_):
    return send("POST", "/login", {"username": "ana", "password": "wrong"})[0]


def wait():
    start = time.perf_counter()
    send("GET", "/products?limit=1", token=token)
    return round((time.perf_counter() - start) * 1000)


print("alone:", wait(), "ms")
with ThreadPoolExecutor(60) as pool:
    start = time.perf_counter()
    answers = pool.map(guess, range(60))
    time.sleep(0.5)
    print("during the guesses:", wait(), "ms")
    print("statuses:", set(answers), "guesses per second:", round(60 / (time.perf_counter() - start)))
```

Run it with `python guesses.py`.

## Expected results

On Linux, with PostgreSQL 17 in Docker and 4 cores that other programs were also using. Your numbers will be different:

```text
alone: 19 ms
during the guesses: 1910 ms
statuses: {401} guesses per second: 18
```

Eighteen guesses per second is slow for someone who tries every word, but it is about one and a half million in a day, and nothing counts them. The second number is worse: 60 logins at the same time made a small request of Ana wait a hundred times longer. After running the script twice, the memory of the service had gone from 81 MB to a peak of 940 MB. What protects the password also gives a way to stop the shop, without knowing any password.

The item in the review becomes: "Guesses without a limit. Today: each guess is slow, and nothing counts them. Solve before anyone outside the shop reaches the service".

## Common errors

Writing only what is good: a review without open items was not finished. Marking everything as urgent: then nothing is. Trusting that nobody knows the address: `/docs` shows every operation, and the protection must work even so. Solving the interesting item before the dangerous one.

## Safety

Measure only services that are yours, and stop when you have the number. If the repository is public, an open weakness of a service in real use does not go into it. Here the service runs only on your machine with invented data, so the page can be complete.

## Guided activity

1. Write `docs/security.md` with two tables. "Protected" has the risk, what stops it and the test that proves it. "Open" has the risk, what happens today and before what it must be solved. Look at least at these: a request without login, a seller who hides a loss, a stolen copy of the database, a stolen token, the traffic between the client and the service, the sample people, `/docs`, and the `quantity` column after many large purchases.
2. Order the open ones by risk. Then imagine that the service moves tomorrow to a computer in the shop, on its network. Does the order change?
3. Close the milestone. Delete `guesses.py`. Change the version in `app/__init__.py` to `0.4.0`, and the first line of `app/main.py` to say what the service does now. Restart it and run:

```bash
python -m app.seed
python -m pytest -q
python ../backend-capstone-study-guide/practice/check.py 0.4
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.4/app app
```

The checker logs in as marina and ana, and records one product called `CHECK-` and a random code each time. Compare with the [answer](../answers/README.md#basic-security-review).

## Summary

What would someone gain, and what stops them today? Write both answers, order by risk, and give each open item the moment before which it must close. Your Stockhouse is now at milestone 0.4.

## Navigation

[Guide](../../../README.md) · [Previous: Recording Who Did It](../who-did-it/README.md)
