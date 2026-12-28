# Risks and Unknowns

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Order the risks of the project and reduce the largest one with a small experiment

## Prerequisites

[Scope and Non-goals](../scope-and-non-goals/README.md). For the experiment, the database of M00 running, the environment active and the address set in `STOCKHOUSE_DATABASE_URL`.

## Concepts

A plan is a list of things that you believe. Some of them are wrong, and the expensive ones are those that you discover in the last week. A **risk** is something that may happen and would cost you. Give it two words, high, medium or low: one for the **chance** and one for the **loss**. Put first the ones that are high in both.

The words are a guess, and that is fine: they serve to choose what to do first. Then each risk needs an answer: something that you will do, and when. "Be careful" is not an answer.

Sometimes the best answer is an **experiment**: a small program that answers one question and is then thrown away. Write the question before you run it, and what each result would change in the plan. An experiment that cannot change the plan is only fun.

## Examples

The largest risk of this project already happened once: two sellers, one number. But that was with spreadsheets. The question is: does it also happen with PostgreSQL, if the code reads the balance and then writes the new one? If not, R3 is simple. If it does, the plan needs a test and a decision before anything depends on it.

The script [oversell.py](../../../practice/m01/risks-and-unknowns/oversell.py) is **wrong on purpose**, so do not copy its code into your service. It creates a table with 5 units and starts 20 sellers. Each one does this:

```python
    seen = connection.execute("SELECT quantity FROM oversell_experiment").fetchone()[0]
    time.sleep(pause)  # the seller talks to the customer
    if seen < 1:
        return False
    connection.execute("UPDATE oversell_experiment SET quantity = %s", (seen - 1,))
    return True
```

Before you go on, write how many sales you expect. Then, in `my-stockhouse`, run it. The command is the same in PowerShell:

```bash
python ../backend-capstone-study-guide/practice/m01/risks-and-unknowns/oversell.py
```

## Expected results

This was run on Linux, with PostgreSQL 17 in Docker:

```text
units before:          5
sellers at once:       20
sales accepted:        20
sold without stock:    15
balance in the table:  4
```

The risk is real. Fifteen units were sold and do not exist, and no error appeared. The balance is even worse: it says 4, as if one sale had happened, because the sellers read 5 and each one wrote 4 over the other. PostgreSQL did exactly what it was asked. The defect is in the gap between reading and writing.

The experiment does not say how to solve it. That belongs to M04. What changes today is the plan: it now has a test to write, Q1, and a decision to make.

## Common errors

Listing thirty risks: nobody reads them, so keep the four or five that would change what you do. "The database may stop" without an answer: say what the shop does during that hour. Turning the experiment into the product: it has no tests and was written to break. Trusting one run that shows no problem: simultaneous defects depend on timing.

## Safety

The script creates only the table `oversell_experiment` and drops only that table: at the end, and also at the start, in case an interrupted run left it. Run it only in the practice database. Never try an experiment like this in a database that someone uses.

## Guided activity

1. Predict the last three lines for each option, and only then run it: `--sellers 1`, `--sellers 5` and `--pause 0`. Which result is the most dangerous for Marina, and why?
2. Create `docs/plan.md` with a table of risks: risk, chance, loss and answer. Use the two sellers and three more: the balance may disagree with its history, the first count is typed by people, and Marina has seen nothing yet. Put them in order.
3. Add one risk of your own project that is not about code, with its answer.

Compare with the [answer](../answers/README.md#risks-and-unknowns).

## Summary

Order the risks by chance and loss, and give each one an action. For the largest, a small experiment today is cheaper than a surprise in the last week.

## Navigation

[Guide](../../../README.md) · [Previous: Scope and Non-goals](../scope-and-non-goals/README.md) · [Next: Vertical Slices](../vertical-slices/README.md)
