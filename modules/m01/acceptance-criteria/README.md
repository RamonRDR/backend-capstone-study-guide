# Acceptance Criteria

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Describe the expected result of a story with examples, including a refusal

## Prerequisites

[Writing Requirements](../requirements/README.md), with R1 to R7 and Q1 to Q4 in `docs/requirements.md`.

## Concepts

"Never let a balance go below zero" seems clear. But North has 25 lamps and someone asks for 26. Does the service refuse everything, or deliver 25? What does the seller read? Is the attempt recorded? Two developers would build two different things, and both would say that R3 is ready.

**Acceptance criteria** are examples that close these doubts before the code. Each one has three parts: what exists before, one action and the expected result. Real numbers are better than words, because "a normal withdrawal" means something different to each reader.

The examples belong to a **story**, one sentence that says who needs it and why. To choose them, look at four places:

1. The ordinary case.
2. The last value that is accepted and the first one that is refused.
3. A request that never makes sense, such as a negative quantity.
4. The situation that caused the problem of the client.

Examples do not cover everything, and forty of them would hide the important ones. Five to eight for each story are usually enough.

## Examples

The story of R3, written with Marina: "As a seller, I want to withdraw what I sold, so that the next seller sees the real number." Its first three examples:

| Before | Action | Expected |
|---|---|---|
| North has 25 lamps | Withdraw 10 | Accepted. North has 15, and the history has one more line, with -10 |
| North has 25 lamps | Withdraw 25 | Accepted. North has 0 |
| North has 25 lamps | Withdraw 26 | Refused, and the answer says that 25 are available. North still has 25, and the history does not change |

## Expected results

The three lines answer the questions of the start. Nothing is delivered in part, the seller reads how many are left, as Marina asked, and a refused attempt does not enter the history. The last part is the one that people forget: a refusal has two results, what the seller sees and **what did not change**.

The examples do not mention an address, a status code or a table. Marina can read them and say "yes" or "no, not like that". In a later milestone, each line becomes an automated test.

## Common errors

Only the happy path: 10 of 25 works in the wrong service too. "An error appears" as the expected result: a crash is also an error, so say what the person reads. Two actions in one example: when it fails, you do not know which one failed. Skipping the exact limit: many defects live between 25 and 26.

## Safety

Use invented customers and quantities in the examples. They will be copied into tests, issues and demonstrations, and a real name in one of them ends up in many places.

## Guided activity

1. Create `docs/acceptance.md` with the story and the three examples. Then add three lines: the units that are set aside, a quantity that never makes sense and the day of the 12 lamps. For the first one, North has 25 lamps, 20 of them are set aside, and a seller wants 10.
2. Write the story and four examples of R4, moving units between warehouses. Two of them must be refusals.
3. A service accepts the withdrawal of 26 and leaves North with 0. Which line catches it? Which mistake would still pass if that line ended at the word "Refused"?

Compare with the [answer](../answers/README.md#acceptance-criteria).

## Summary

An acceptance criterion is an example with a state before, one action and an expected result. Include the exact limit and a refusal, and say what the refusal leaves untouched.

## Navigation

[Guide](../../../README.md) · [Previous: Writing Requirements](../requirements/README.md) · [Next: Scope and Non-goals](../scope-and-non-goals/README.md)
