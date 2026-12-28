# Resources and Operations

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Turn the stories into resources, methods and status codes before writing routes

## Prerequisites

[Decision Records](../decision-records/README.md), with `docs/domain.md` and `docs/acceptance.md` open.

## Concepts

A route is easy to write and hard to take back, because other programs start to call it. So decide the list of operations on paper, where a change costs one line. Go through each story and ask three questions:

1. **What is the resource?** Usually a name from `docs/domain.md`, in the plural: `/products`, `/movements`.
2. **What does the client do with it?** `GET` reads and changes nothing. `POST` asks the server to create something or to start an action. `PUT` replaces what exists at that address with what the client sends.
3. **How can it end?** One success, and each refusal with its status.

Stockhouse needs only a few statuses:

| Status | Meaning here |
|---:|---|
| 200 | Done, and here is the result |
| 201 | Something new was recorded |
| 404 | That product, warehouse or reservation does not exist |
| 409 | The request is valid, but does not fit the state of the stock now. Later it may |
| 422 | The request itself is wrong, and will be wrong tomorrow too |

For the general rules about addresses, there is an optional lesson, [resources and URI design](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m04/resources-and-uris/README.md).

## Examples

Take the story of the withdrawal (R3): "I want to withdraw what I sold, so that the next seller sees the real number". Two designs look possible:

```text
A. PUT /balances/LAMP-E27/NORTH    "the balance is now 15"
B. POST /movements                 "10 units of LAMP-E27 left NORTH, for a sale"
```

North has 25 lamps. Ana sells 10 and Bruno sells 5, at the same time. Follow each design:

| Step | A. `PUT` of the balance | B. `POST` of a movement |
|---|---|---|
| Both read | 25 and 25 | They do not need to read |
| Ana sends | "It is now 15" | "10 left" |
| Bruno sends | "It is now 20" | "5 left" |
| The balance says | 20 | 10 |

## Expected results

With A, the sale of Ana disappears, and the shelf has 10 lamps while the system says 20. The client did the subtraction with an old number. With B, the client says what happened, and the server, which has the current number, does the calculation. It also receives the reason, which R7 needs.

So the first line of the contract is ready. There is no address to write a balance, and that is on purpose:

| Operation | Success | Refusals |
|---|---|---|
| `POST /movements` | 201 | 404 unknown code, 409 not enough units, 422 quantity of 0 or -5 |

`POST` has its own cost: if the client repeats it because the answer was lost, the withdrawal happens twice. Q2 already asks for a solution, and M04 builds it.

## Common errors

Copying the tables into addresses: Marina never asked to edit a row. Putting the action in the address of everything, such as `/createMovement`: the method already says it. Answering 200 with "error" in the body: a program that reads the status believes that the sale happened.

## Safety

Mark now which operations change something. In M05 each one will need a person and a role, and a route that nobody listed is a route that nobody protects.

## Guided activity

Create `docs/api.md` with the table of operations. Start from the line above, and add what these stories need:

1. List the products, and say how many units of one product are in each warehouse (R2).
2. Move 10 lamps from North to South (R4). Is it one operation or two movements sent by the client?
3. Set units aside, and later release or deliver them (R5).
4. Correct a wrong balance (R6), and explain a balance with its history (R7).

For each operation, write the success and the refusals. The fields of the body come later, with each route. Compare with the [answer](../answers/README.md#resources-and-operations).

## Summary

Start from the story, not from the table. The client says what happened, the server calculates, and the status says how it ended.

## Navigation

[Guide](../../../README.md) · [Previous: Decision Records](../decision-records/README.md) · [Next: One Error Format](../one-error-format/README.md)
