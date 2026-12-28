# Testing the Rules

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Test the business rules without a server or a database

## Prerequisites

[A Test Plan by Risk](../a-test-plan-by-risk/README.md), with everything committed. PostgreSQL is needed only once, to run the whole suite.

## Concepts

The rules of the stock receive numbers and answer with a number or a refusal. That is why M04 tested them with a table of cases, without a server or a database. A table has a weakness: it holds only the situations that someone imagined.

At this level there is another way. The numbers that matter are small, and each call takes less than a millionth of a second, so a test can try **every** small case. It needs a sentence that is true for all of them, and the sentence must not copy the code. The code says "what leaves must be available". The test says the same fact from the other side: "what stays must cover the units set aside".

The price is reading. A table of examples can be shown to Marina, and a loop cannot. So the loop finds, and the table explains.

## Examples

Someone wants to "simplify" the rule. In `balance_after`, in `app/rules.py`, make this wrong change on purpose:

```python
    available = balance - reserved or balance
```

Run the whole suite. Then create `tests/test_lab.py`, a file only for this lesson:

```python
from app import rules


def test_every_small_case():
    """What stays must cover the units set aside. Nothing else is refused."""
    for balance in range(31):
        for reserved in range(balance + 1):
            for change in range(-35, 36):
                fits = balance + change >= reserved
                try:
                    after = rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH")
                except rules.NotEnoughUnits as refusal:
                    assert not fits and refusal.extra == {"available": balance - reserved}
                else:
                    assert fits and after == balance + change
```

```bash
python -m pytest -q tests/test_rules.py tests/test_lab.py -l
```

## Expected results

The suite of 150 tests accepts the defect. The loop does not, and `-l` shows the values that broke it. Run on Linux with PostgreSQL 17 in Docker, shortened:

```text
balance    = 1
change     = -35
reserved   = 1
FAILED tests/test_lab.py::test_every_small_case - AssertionError: assert (not...
1 failed, 19 passed in 0.05s
```

With the correct rule, the loop tries 35,216 cases in 0.02 s. Through the API, one sale took about 0.05 s here, so the same cases would need almost half an hour, by calculation and without counting the setup.

## Common errors

Copying the formula of the code into the test: both are wrong together, and the test passes. Random numbers without writing them down: the test fails today, passes tomorrow, and nobody knows which case it was. A mock of the database to test a rule: if the rule needs one, it is in the wrong place. Checking only that something was refused: the refusal also carries a number, and the seller reads it.

## Safety

You are breaking the real code on purpose. Commit before each experiment, make one change at a time, and finish with `git status`: `app/rules.py` must not appear in the list.

## Guided activity

1. Explain the defect in the words of Marina: what may now be sold? Why did no case of `test_rules.py` see it?
2. Add one line to the cases of `test_the_refusal_says_how_many_are_available`, with numbers that Marina would understand, and see it fail. Then repair the rule and see it pass. Keep this case.
3. Try these two changes, one at a time, and predict before each run how many tests notice. In the refusal, replace `available=available` with `available=balance`. In the `if`, delete `change < 0 and`. One of them is noticed by nobody. Is a test missing?
4. Decide whether `test_lab.py` stays in the project, and write the reason.

Compare with the [answer](../answers/README.md#testing-the-rules).

## Summary

A rule that depends only on its arguments can be tested with every small case. State the fact in another way than the code does, and turn each surprise into one example that a person can read.

## Navigation

[Guide](../../../README.md) · [Previous: A Test Plan by Risk](../a-test-plan-by-risk/README.md) · [Next: Testing with PostgreSQL](../testing-with-postgresql/README.md)
