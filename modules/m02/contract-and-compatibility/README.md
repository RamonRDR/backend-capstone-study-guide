# Contract and Compatibility

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Tell a compatible contract change from a breaking one and choose where the version lives

## Prerequisites

[One Error Format](../one-error-format/README.md), with operations and errors in your `docs/api.md`, and the service running.

## Concepts

A contract is everything that a client can depend on: addresses, methods, fields, statuses and what they mean. You can change your own code in one commit. You cannot change the program of someone else, and sometimes you do not even know that it exists.

To classify a change, imagine a client written last month that nobody will touch. Does it still work?

| Compatible | Breaking |
|---|---|
| A new operation | Remove or rename an operation or a field |
| A new optional field in the request | A new required field in the request |
| A new field in the answer | The same field or status with another meaning |

The first column has a condition: clients must ignore what they do not know. Write this in the contract, because it is a duty of the other side.

Where does the version live? The version of the service, such as `0.1.0`, says which code is running. Before 1.0, [Semantic Versioning](https://semver.org/) says that anything may change, so a breaking change needs only a clear line in the changelog. After 1.0, Stockhouse keeps the old addresses and puts the new contract beside them, under `/v2`. There is no `/v1` in the first addresses, because they can stay as they are when `/v2` arrives. The price of `/v2` is real, because two contracts must work and be tested at the same time. Other places for the version are in [API versioning strategies](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m09/versioning-strategies/README.md), which is optional.

## Examples

Your `docs/api.md` is a plan. The contract of the running version is at `/openapi.json`, which FastAPI writes from your code. Save this as `operations.py` in `my-stockhouse`, and run it with the service started:

```python
import json
import urllib.request

contract = json.load(urllib.request.urlopen("http://127.0.0.1:8000/openapi.json"))
print("version", contract["info"]["version"])
for path, methods in contract["paths"].items():
    for method, operation in methods.items():
        print(method.upper(), path, *sorted(operation["responses"]))
```

```bash
python operations.py
```

## Expected results

```text
version 0.1.0
GET /health 200
GET /ready 200 503
```

This was run on Linux with PostgreSQL 17 in Docker. Two of the ten planned operations exist, with the planned statuses. The other eight are promises, so the plan needs a column that says since when each one works: 0.1 for these two and 0.3 for the others. A page that mixes promises and facts makes someone call a route that is not there. Add the column, and delete `operations.py` or keep it out of the commit.

## Common errors

Looking only at the names: a field with the same name and another meaning breaks the client in silence, and that is the worst case. Creating `/v2` for each small change: soon you maintain five contracts. Saying "nobody uses this field" without a way to know it.

## Safety

Sometimes security must break the contract. From 0.4 on, operations that were open will ask who is calling and answer 401 without a login. This is a breaking change, and it is right to make it before 1.0 and announce it. Until then, the service must stay on your own machine.

## Guided activity

Stockhouse 1.0 is in use, and a client written last month will not change. Classify each change as compatible or breaking, and give the reason:

1. `GET /products` also returns the field `unit`.
2. `POST /movements` accepts an optional field `note`.
3. The next month, `note` becomes required.
4. `GET /products/{sku}/movements`, which returned the whole history, now returns only the last 50 lines.
5. A withdrawal from a warehouse that is being counted gets a 409 with a new `type`, `/problems/warehouse-closed`.

Then write the section "Compatibility" of your `docs/api.md`, in at most six sentences, and say how you would deliver change 3. Compare with the [answer](../answers/README.md#contract-and-compatibility).

## Summary

Test each change against a client that will never be updated. Adding is usually safe, and removing, requiring or changing a meaning is not. Decide the rule before the first client arrives.

## Navigation

[Guide](../../../README.md) · [Previous: One Error Format](../one-error-format/README.md) · [Next: Reviewing the Design](../reviewing-the-design/README.md)
