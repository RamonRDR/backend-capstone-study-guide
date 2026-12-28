# A Test Plan by Risk

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Choose the level of each test by the risk it covers and by its cost

## Prerequisites

[Basic Security Review](../../m05/basic-security-review/README.md), with milestone 0.4 in `my-stockhouse` and all its tests passing.

## Concepts

The tests of Stockhouse came one by one, each with its slice. Together they are 150, and nobody has asked whether they are the right ones. A number of tests says how much was written, not what would be noticed. In this module the service does not change. The suite does.

Start from what would cost Marina more, and ask two questions about each risk. Where must a test be, at least, to see this defect? And what does that place cost?

| Level | What it can see | What it cannot see |
|---|---|---|
| The rule alone | A wrong decision, with the numbers it received | Whether the numbers were right |
| Through the API, with PostgreSQL | The whole path of one request | Two requests that meet |
| Simultaneous requests | A missing lock | Which line is wrong |
| Migrations with data | Rows that change or disappear | The behavior of the service |

Choose the cheapest level that can see the defect. A more expensive one also sees it, but it is slower and says less about the cause.

## Examples

First, measure the price of two levels in your own suite:

```bash
python -m pytest -q
python -m pytest -q tests/test_rules.py
python -m pytest -q tests/test_stock.py --durations=6
```

Then create `docs/testing.md` with the first risk of your `docs/plan.md`:

```markdown
# Test plan

| Risk | Level of the test | File |
|---|---|---|
| Two sales pass through the same units | Simultaneous requests, with a real PostgreSQL | `test_stock.py` |
```

This risk needs the expensive level. The rule receives 25 and decides well, and one request alone also works. The defect exists only between two requests, so no cheaper test can see it.

## Expected results

Run on Linux with PostgreSQL 17 in Docker, shortened:

```text
150 passed in 25.01s

19 passed in 0.02s

0.52s call     tests/test_stock.py::test_opposite_transfers_do_not_block_each_other
0.32s call     tests/test_stock.py::test_twenty_sellers_and_five_units
0.20s setup    tests/test_stock.py::test_a_sale_leaves_one_line_in_the_history
36 passed in 8.90s
```

Your times and counts may be different. Look at the proportion: 19 cases of the rules cost almost nothing, and each test with the database pays about 0.2 s of `setup` before it begins. In one full run here, the setups added up to 16 s and the tests themselves to 9 s. [Testing with PostgreSQL](../testing-with-postgresql/README.md) reduces that part.

## Common errors

Testing everything through the API because "it is the real thing": the suite gets slow, and people stop running it. Testing everything alone because it is fast: each piece is right, and the lock is missing. Writing the plan from the list of files: `settings.py` gets as much attention as the stock. Reading the coverage as a grade: a line that ran is not a result that was checked.

## Safety

Your suite creates and deletes a schema, `stockhouse_tests`, in the database of the variable `STOCKHOUSE_DATABASE_URL`. It never touches your sample data. Even so, do not run tests with an address of a database that other people use.

## Guided activity

1. Add these risks to the table, in the order of what they would cost Marina. For each one, choose the cheapest level that sees it, and look in `tests/` for the file that does it today. Write "nobody" when there is none.

- A rule accepts what it should refuse.
- A migration loses or changes old rows.
- A program that uses the API stops working after a change.
- An operation is left open, or a role may do too much.
- A list repeats or loses lines.

2. Write a section "What it does not test" with three items, each with its reason.

Compare with the [answer](../answers/README.md#a-test-plan-by-risk). For the idea in general, see [risk-based strategy](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m08/risk-based-strategy/README.md).

## Summary

List the risks by their cost, give each one the cheapest test that can see it, and write what stays out. The empty places of the table are the work of this module.

## Navigation

[Guide](../../../README.md) · [Next: Testing the Rules](../testing-the-rules/README.md)
