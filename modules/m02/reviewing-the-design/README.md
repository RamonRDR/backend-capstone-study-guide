# Reviewing the Design

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Walk through each story on paper and find what the design does not answer

## Prerequisites

[Contract and Compatibility](../contract-and-compatibility/README.md), with all your documents: requirements, acceptance examples, names, decisions and contract.

## Concepts

Each document may look right alone and the group may still have a hole. The reservation is in the names, the withdrawal is in the contract, and nobody wrote what one does to the other. Reading everything again rarely finds this, because each page makes sense.

A walkthrough does. You take one example with real numbers and play the part of the computer, on paper. At each step you may use only what is written:

1. Write the state before: balances, reservations and history.
2. Send the operation of the contract, and follow each step.
3. Write the state after and the answer, and compare with the expected one.
4. When you have to say "obviously", stop. You found something that is not written.

A hole found here costs one sentence. After M03 it may cost a migration. A walkthrough has limits: it finds what is missing for the stories that you have, and not the story that nobody told you.

## Examples

Walk through a transfer (R4). North has 25 lamps, South has 3, and someone moves 10 from North to South:

| Question | What the documents say |
|---|---|
| Which operation? | `POST /transfers`, with 201 |
| Which balances change? | North goes to 15 and South to 13, together or not at all |
| What enters the history? | Two movements, -10 in North and +10 in South |
| With which reason? | `purchase`, `sale` or `correction`, and none of them is true |
| If the client repeats the request? | Q2 says that the stock changes once, and the contract does not say how the client marks a repetition |

## Expected results

The numbers work, and the walk finds two real holes in the design of this guide. Neither stops M03, which creates products, balances and simple movements. So they are not solved in a hurry. They go to a list at the end of `docs/api.md`, each with the moment in which it must have an answer:

```markdown
## Open questions

- Which reason do the two movements of a transfer have? Before the transfer slice, in 0.3.
- How does a client say "this is the same request again"? Before the first `POST` is used, in 0.3.
```

A review that ends with open questions is a good review. The danger is a question that only you remember.

## Common errors

Walking only the happy case: the holes live in the refusals. Correcting the design in your head while you walk: write the missing sentence, because the next reader does not have your head. Continuing until there are no more questions: stop when the next slice can start.

## Safety

Do one walk as someone who wants to cheat or who makes a mistake: withdraw -5, release the reservation of another seller, send the same delivery twice. Write what the design answers today. Who may do each thing is decided in M05, but the question can enter the list now.

## Guided activity

Someone on the team wrote the steps of a withdrawal. The text has one planted hole:

```text
POST /movements, for a sale

1. If the quantity is less than 1: 422, invalid-request.
2. Find the product and the warehouse. If one is missing: 404, not-found.
3. Lock the row of the balance and read it.
4. If the quantity is greater than the balance: 409, not-enough-units,
   with the balance in the field "available".
5. Subtract the quantity and add one movement, in the same transaction.
6. Answer 201.
```

1. Walk through the six examples of the withdrawal, which are in your `docs/acceptance.md`: withdraw 10, 25 and 26 from 25 lamps; withdraw 10 from 25 with 20 set aside; withdraw 0 or -5; and 20 sellers withdrawing 1 from 5. Write the state after and the answer of each one.
2. Which example gives a wrong result? Correct the steps, and say which of your documents already had the answer.
3. North has 25 lamps and nothing set aside. At the same time, someone sells 10 and someone else sets 20 aside. What must the operation `POST /reservations` do so that your correction works?

Commit your documents: they are the plan of M03 and M04. Compare with the [answer](../answers/README.md#reviewing-the-design).

## Summary

Play the computer with real numbers and use only what is written. Correct the holes that stop the next slice, and give a date to the others.

## Navigation

[Guide](../../../README.md) · [Previous: Contract and Compatibility](../contract-and-compatibility/README.md)
