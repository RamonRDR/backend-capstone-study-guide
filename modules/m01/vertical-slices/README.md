# Vertical Slices

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Split the work into slices that go from the request to the database and can be shown

## Prerequisites

[Risks and Unknowns](../risks-and-unknowns/README.md), with the risks in `docs/plan.md`.

## Concepts

The natural way to split a service is by layers: first all the tables, then all the rules, then all the routes. It looks tidy. But until the last layer is ready, nothing works, nobody can try it, and every misunderstanding waits for the last week.

A **vertical slice** cuts in the other direction. It takes one small thing that a person wants and does it completely: the request, the rule, the table and the test. A slice is good when you can finish this sentence: "when it is ready, Marina can see that..."

Two rules give the order. A slice that others need comes first. Among the rest, the one with the largest risk comes first, because it can still change the plan.

Slices have a cost. You open the same files many times, and a table made for the first slice may need to change for the third. That is why M03 teaches how to change a table safely. In exchange, if the time ends early, you have a small service that works, and not three layers that do not meet.

## Examples

The same work, split in two ways. The weeks are an example:

| End of week | By layers | By slices |
|---:|---|---|
| 1 | All the tables | See how many units are in each warehouse |
| 2 | All the rules | Record an entry and a withdrawal, and refuse the 26th lamp |
| 3 | All the routes | Move units between warehouses |
| 4 | All the tests | Set units aside |

## Expected results

Imagine that Marina says at the first demonstration: "I also need to see the products that have none". By slices, she says it at the end of week 1, and one query changes. By layers, she says it at the end of week 3, and the change crosses everything that was built.

Now imagine that week 4 does not exist. By slices, the shop keeps setting units aside by hand, as it does today, and uses the rest. By layers, it receives a service without tests.

## Common errors

Calling a layer a slice: "the tables of reservations" shows nothing to Marina. A slice that is too large: "movements, transfers and reservations" is three, and the "and" gives it away. Leaving the test for a final slice: the slice is ready only when its acceptance examples pass. Starting with the easiest slice because it feels good: the largest risk stays hidden.

## Safety

A slice that works invites someone to use it. Until login arrives, anyone who reaches the service can change the numbers. Show the first slices on your own machine with invented data, and say why they are not ready for the shop.

## Guided activity

1. A plan has four steps: "create all the tables", "write the code of reservations", "record a withdrawal and refuse it when there is not enough" and "write the tests". Which ones are slices? Replace the others with slices.
2. In `docs/plan.md`, write the slices of Stockhouse, from the first start of the service to the delivery. For each one: its order, what can be shown and which requirements it serves. Check that each of R1 to R7 and Q1 to Q4 appears once.
3. Choose two neighboring slices and explain, in one sentence, why they cannot change places, or why they can.

Compare with the [answer](../answers/README.md#vertical-slices).

## Summary

Split the work by what can be shown, not by the parts of the code. First what the others need, then what has the most risk. If the time ends, what is ready works.

## Navigation

[Guide](../../../README.md) · [Previous: Risks and Unknowns](../risks-and-unknowns/README.md) · [Next: Issues and Milestones](../issues-and-milestones/README.md)
