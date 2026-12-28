# Testing the Contract

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Detect a breaking change of the API before a client does

## Prerequisites

[Testing with PostgreSQL](../testing-with-postgresql/README.md), with the new suite passing and everything committed. This lesson needs no database.

## Concepts

Someone at Lumen writes a small program for the till, and it reads the field `balance` of each sale. Next month you rename that field, change your tests with it, and everything passes. The program of the till stops. Your tests did not protect it, because they changed together with the code.

What is missing is a copy of the promise that does not follow the code by itself. FastAPI already writes the contract. If you save it in a file of the repository, `contract.json`, two questions can be answered without starting anything:

- **Does the code keep the promise?** Something that a client uses today is gone, changed its type or now asks for more. This is a breaking change.
- **Is the promise up to date?** Something was added. Nobody breaks, but the file must say so.

The cost is one more step in each change of the API, and that is the point. A new promise becomes a decision that appears in the review, and not an accident.

## Examples

Bring the tool of the milestone, save the promise of today and compare:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tools/contract.py tools/
python tools/contract.py save
python tools/contract.py
```

Read the function `breaking_changes` of the tool: it walks through the old contract and looks for each part in the new one. Then create `tests/test_contract.py`, with one test for each question:

```python
"""The promise in contract.json against the code of today. No database is needed."""
import json

import pytest

from tools.contract import PROMISED, breaking_changes, current


@pytest.fixture(scope="module")
def promised():
    return json.loads(PROMISED.read_text(encoding="utf-8"))


def test_the_code_keeps_the_promise(promised):
    assert breaking_changes(promised, current()) == []


def test_the_promise_is_up_to_date(promised):
    """A compatible change also needs a new promise: python tools/contract.py save"""
    assert current() == promised
```

Commit `contract.json`, the tool and the tests. Now make two wrong changes, one at a time, and run the tool and the tests after each one. In `app/schemas.py`, `expires_in` of `LoggedIn` becomes `str` in place of `int`. In `app/routes.py`, the route of transfers loses the 409, so that it says `refusals(404, 422)`.

## Expected results

The two answers of the tool, run on Linux:

```text
POST /login 200: the type of expires_in changed
1 breaking change(s).

POST /transfers: the status 409 is gone
1 breaking change(s).
```

Both tests fail each time, in 0.1 s. The second change is subtle: the service still answers 409, and only the contract forgot it. Someone who writes a new client from the contract would not prepare for a refusal that will come.

The same tool also tells a real story. Comparing the contracts of milestones 0.3 and 0.4, it found 33 breaking changes: 11 operations that now ask for a login, and 22 new limits. They were right, and made on purpose before 1.0. The tool does not forbid them. It makes you say them aloud.

## Common errors

Running `save` because a test is red: this erases the promise that the test was protecting, so run the comparison first and read it. Saving in the pipeline, automatically: the promise follows the code again, and nobody decides. Comparing only the text of the two files: a new optional field and a removed one look equally serious.

## Safety

`contract.json` goes to the repository, so read it once: examples and descriptions must have invented data only, and no address or name of a real machine. It shows which operations exist, and `/openapi.json` already does.

## Guided activity

Undo the two changes. For each new one below, predict what the tool says and which of the two tests fails. Then try it and undo it.

1. `MOST = 100_000` in `app/schemas.py`.
2. A new line in `NewTransfer`: `note: Name | None = None`.
3. A fourth state, `"expired"`, in the list of `Reservation`.
4. The description of `expires_in` becomes `"In minutes."`, and the service will send minutes.

Which of the four would you accept with a `save`, and what would you do with the others? Compare with the [answer](../answers/README.md#testing-the-contract).

## Summary

Keep the promise in a file that changes only when someone decides. A tool finds what is gone or asks for more, and a person still reads the difference, because a tool does not understand meaning.

## Navigation

[Guide](../../../README.md) · [Previous: Testing with PostgreSQL](../testing-with-postgresql/README.md) · [Next: Testing Simultaneous Requests](../testing-simultaneous-requests/README.md)
