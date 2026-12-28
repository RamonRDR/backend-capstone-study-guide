# Judging the Suite

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Plant defects in Stockhouse and find which ones the tests miss

## Prerequisites

[Testing Migrations](../testing-migrations/README.md), with everything committed, the repair of `migrations/env.py` included.

## Concepts

A green suite has two explanations: the service is right, or the tests do not look. During this module you separated the two by hand: you broke the code, ran the tests and undid the change. A program can do it for you, with a list of defects that you choose.

`tools/judge.py` copies the project to a temporary folder, plants one defect, runs the suite in a schema of its own and writes **caught** or **MISSED**. The list, `tools/defects.json`, has twelve. Each one is a mistake that a person could really make, taken from the risks of `docs/testing.md`. A missed defect is not a problem of the service. It is a hole in the net.

The cost is time, one run of the suite for each defect, and choosing. Twelve of twelve does not mean "no defects". It means that these twelve cannot come back in silence.

## Examples

Bring the judge and its list, and run it:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tools/judge.py tools/
cp ../backend-capstone-study-guide/stockhouse/0.5/tools/defects.json tools/
python tools/judge.py
```

It writes about five defects and then stops writing. If nothing new appears for two minutes, press Ctrl+C; a long error is normal here. The sixth defect is "the page repeats a movement": each page begins with the last line of the previous one. Look at `read_pages`, in `tests/test_catalog.py`. It has `while True`, and with this defect the last page never comes. A test that never ends is not a test that fails, so give it a limit:

```python
def read_pages(shop, path, limit, between=lambda: None):
    seen, after = [], None
    for _ in range(20):  # with a defect, the pages may never end
        page = shop.get(path, params={"limit": limit} | ({"after": after} if after else {})).json()
        seen += page["items"]
        after = page["next"]
        if after is None:
            return seen
        between()
    raise AssertionError("the pages do not end")
```

Judge only this defect, by a part of its name, and then all of them:

```bash
python tools/judge.py "the page"
python tools/judge.py
```

## Expected results

Run on Linux with PostgreSQL 17 in Docker, in 56 s with four cores. This is the first half; the other six were caught:

```text
caught  the balance is read without a lock
        FAILED tests/test_simultaneous.py::test_a_request_waits_and_then_sees_the_new_balance[/movements-body0]
caught  transfers lock in the order of the request
        FAILED tests/test_stock.py::test_opposite_transfers_do_not_block_each_other
MISSED  the state of a reservation is read without a lock
caught  units set aside can be sold
        FAILED tests/test_rules.py::test_the_refusal_says_how_many_are_available[25-20--10-5]
MISSED  a closed reservation still reduces the list
caught  the page repeats a movement
        FAILED tests/test_catalog.py::test_pages_give_each_item_once[1]
10 of 12 defects caught.
```

The contract that forgets a refusal and the migration that loses corrections would also be missed by the suite of 0.4. You closed those two holes in the last lessons.

## Common errors

Choosing defects that you know the tests catch: the number is beautiful and teaches nothing. Counting a crash as caught: a defect that breaks an import proves nothing about your checks, so read which test failed. Changing the service to please the judge: when a defect is missed, the test is what changes. Running the judge on every save: use it when the suite changes, or before a delivery.

## Safety

The judge never changes your files: the defects exist only in the copies, which it deletes. Its schemas are called `stockhouse_judge_` and a number. If you interrupt it and one stays, the next run removes it. Never copy a line of `defects.json` into the service.

## Guided activity

1. "The state of a reservation is read without a lock" is missed by `test_a_reservation_is_delivered_once_by_twenty_requests`, in `tests/test_stock.py`, which was written for exactly this. Follow the second delivery with the numbers of the test, and find who refuses it. Change the numbers, not the service.
2. "A closed reservation still reduces the list" has no test at all. Write it in `tests/test_catalog.py`, for a released and for a delivered reservation, with `GET /products`.
3. Run the judge until it says 12 of 12, and commit. Then finish the milestone. These files put all the simultaneous tests together and add a test of the cost of a password:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_simultaneous.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_stock.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_access.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_catalog.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/app/main.py app/
```

In `app/__init__.py`, change the version to `0.5.0`. Predict which test fails now, and repair it. Update the files named in `docs/testing.md`. With the service restarted, migrated and with the sample data, run the final check. It logs in as marina and ana, and records one product `CHECK-` each time:

```bash
python -m pytest -q
python tools/judge.py
python ../backend-capstone-study-guide/practice/check.py 0.5
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.5/tests tests
```

4. Go one step beyond the milestone. Someone deletes `warehouse_id=warehouse` from `reserved_units`, in `app/stock.py`. What would Marina notice? Do not change the service. Add the defect to `tools/defects.json`, see what the judge says, and only then write the test.

Compare with the [answer](../answers/README.md#judging-the-suite). For the idea in general, see [planted defects](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m07/planted-defects/README.md).

## Summary

Tests judge the code, and planted defects judge the tests. When a real defect escapes, first add it to the list, see it missed, and then write the test. Your Stockhouse is now at milestone 0.5.

## Navigation

[Guide](../../../README.md) · [Previous: Testing Migrations](../testing-migrations/README.md)
