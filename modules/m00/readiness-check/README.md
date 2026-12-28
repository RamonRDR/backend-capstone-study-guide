# Readiness Check

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Check your own starting point with short tasks and choose what to review first

## Prerequisites

[What a Capstone Is](../what-is-a-capstone/README.md). Nothing needs to be installed: read and answer on paper.

## Concepts

This guide joins Python, SQL, HTTP, Git, FastAPI and automated tests. It does not teach them again from the start. You do not need to master them. You need enough to read a short example and find what you do not remember.

The question "do I know SQL?" has no useful answer. A short task does: either your answer matches or it does not. So measure with tasks, and review only what failed. Reviewing everything first is a comfortable way of never starting.

## Examples

This is a task of the same size as the ones in the activity. What does it print?

```python
def balance(changes):
    total = 0
    for change in changes:
        if total + change < 0:
            continue
        total += change
    return total


print(balance([10, -4, -8, 5]))
```

## Expected results

```text
11
```

After 10 and -4 the total is 6. The change of -8 would leave it at -2, so it is skipped, and 5 makes 11. If you wrote 3, you added everything and missed the `continue`. That is a reading mistake, not a gap in your Python. Both count, but only a gap needs a review.

## Common errors

Looking at the answer before you write yours: reading a solution feels like knowing it. Treating one miss as proof that you are not ready: it only tells you which lesson to open. Skipping the list because you finished a course: the task takes five minutes and costs nothing.

## Safety

The tasks use invented data and run nothing. When you review with an example from somewhere else, read it before you run it, above all if it deletes files or tables.

## Guided activity

Write each answer before you open the solution.

1. SQL. The table `movements` has the rows below. Which rows does the query return?

```text
sku     change
LAMP        10
LAMP        -4
CABLE        3
CABLE       -3
SWITCH       7
```

```sql
SELECT sku, SUM(change) AS quantity
FROM movements
GROUP BY sku
HAVING SUM(change) > 0
ORDER BY sku;
```

2. HTTP. A client asks to withdraw 50 units and there are only 12. Should the status start with 2, 4 or 5? Why?

3. Git. You are on `main` and changed the file `stock.py`. Write the commands that record this change on a new branch called `fix-balance`.

4. FastAPI. What does the request `GET /products/LAMP?limit=abc` receive?

```python
@app.get("/products/{sku}")
def product(sku: str, limit: int = 10) -> dict[str, object]:
    return {"sku": sku, "limit": limit}
```

5. Tests. The only test of the function `balance`, from the example, is below. Which rule of the function can break without any test failing? Write the missing test.

```python
def test_balance_adds_the_changes():
    assert balance([10, -4]) == 6
```

Compare with the [answer](../answers/README.md#readiness-check), which also says what to review.

## Summary

Measure with short tasks instead of a feeling. Review only what failed, and start: the project itself will show the rest.

## Navigation

[Guide](../../../README.md) · [Previous: What a Capstone Is](../what-is-a-capstone/README.md) · [Next: The Client and the Request](../the-client-and-the-request/README.md)
