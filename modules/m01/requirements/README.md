# Writing Requirements

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Write functional and quality requirements that someone else can check

## Prerequisites

[Asking the Right Questions](../asking-the-right-questions/README.md), with Marina's answers in `docs/requirements.md`.

## Concepts

Marina wrote "a modern system that never fails". If you deliver on March 1 and she says "this is not modern", who is right? Nobody can tell. A **requirement** is a sentence that ends this kind of discussion: someone who does not know you can look at the service and answer yes or no.

There are two kinds:

- **Functional:** what the service does. "Move units between warehouses."
- **Quality:** how well it does it. It needs a number or a situation, and a way to check it.

A useful test is to ask: "what would I show to prove that this is not met?" For "never let a balance go below zero", you would show a balance of -3. For "modern", you have nothing to show.

Give each requirement a short ID and write where it came from. The ID lets a test, an issue or a commit point to it. The origin protects you: a requirement that came from no sentence and no answer may be only your own wish. This has a cost, because the list must change when Marina changes her mind. So keep it on one page.

## Examples

Sentence 3 of the message says that two sellers looked at the same number and sold 12 lamps that did not exist. It gives two requirements:

| ID | Requirement | Origin or check |
|---|---|---|
| R3 | Record entries and withdrawals, and never let a balance go below zero | From sentence 3 |
| Q1 | With 20 simultaneous withdrawals of 1 unit and 5 units in stock, exactly 5 succeed | Checked by an automated test |

Compare with two weaker versions of the same idea. "The system must be reliable" cannot be checked. "The system must lock the row of the balance" can be checked, but it is a solution, and it closes a choice that you have not studied yet.

## Expected results

R3 and Q1 look alike, and both are needed. One seller alone can prove R3 on an ordinary day, and the service can still fail Q1 on a busy one. The numbers 20 and 5 are ours: small enough for a test and large enough to provoke the problem. The word "exactly" matters too: accepting 3 would lose sales.

## Common errors

Inventing a number to look serious: "answers in 200 ms" is only useful if someone waits for the answer and you will measure it. Marina never complained about speed, so there is no such requirement yet. Joining three requirements with "and also": one can be ready while the others are not. Writing the screens and tables of your solution: a requirement says what, and the design says how.

## Safety

Write also what must be limited, not only what must be possible. "A balance can be corrected" is dangerous. "Only a manager corrects a balance, and the service records who did it" protects the shop, and came from the same sentence.

## Guided activity

1. Say what is wrong with each sentence, and rewrite it or remove it: (a) "The system never fails." (b) "The list of balances opens fast." (c) "The service has an index on the product code." (d) "The project is easy for someone new on the team."
2. In `docs/requirements.md`, write R3 and Q1. Then write the functional requirements that come from sentences 1, 2, 4, 5 and 6, each with its origin.
3. Write one quality requirement, with its check, for each situation: a seller's connection drops, and the same request is sent again; the database stops for a minute and comes back.

Only then compare with the [answer](../answers/README.md#writing-requirements), and use its numbers, because the next lessons mention them.

## Summary

A requirement can be checked by someone else, says where it came from and leaves the solution open. When a word such as "modern" has no check, find the worry behind it or leave it out.

## Navigation

[Guide](../../../README.md) · [Previous: Asking the Right Questions](../asking-the-right-questions/README.md) · [Next: Acceptance Criteria](../acceptance-criteria/README.md)
