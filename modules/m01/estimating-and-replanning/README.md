# Estimating and Replanning

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Estimate in ranges, compare with the real time and change the plan without hiding it

## Prerequisites

[Issues and Milestones](../issues-and-milestones/README.md), with the risks and the slices in `docs/plan.md`.

## Concepts

Marina asks: "will it be ready on March 1?" You do not know, and she still needs an answer. "Ten hours" sounds sure and is almost always wrong. A **range** is more honest: "6 to 12 hours" says how much you know and how much you do not.

- The low number is the time if nothing goes wrong.
- The high number is the time if one of the problems that you can already imagine happens. It is not the worst case of all.
- When the high number is much larger than the low one, for example four times, you do not understand the work yet. Split it or make an experiment.

Count working hours, not days, and count tests, reading and repairs, not only typing. When a slice ends, write the real time **beside** the first estimate. Never erase the old number, because the difference is what teaches you to estimate the next one.

When the work no longer fits, something must move. The date belongs to Marina: the busy season does not wait. The quality protects her from the 12 lamps. What is left is the scope, and she decides with you what goes out. Cutting in silence, or skipping tests in secret, only moves the problem to March 2.

## Examples

This is a plan after two slices, in hours. The numbers are an example, not a measurement:

| Slice | First estimate | Real | What we learned |
|---:|---|---:|---|
| 1 | 3 to 6 | 5 | Preparing PostgreSQL took longer than the code |
| 2 | 6 to 12 | 14 | The index and the check of the history were not in the estimate |
| 3 | 6 to 10 | | Changed to 8 to 14 after slice 2 |

## Expected results

Slice 1 fell inside its range. Slice 2 passed the top by 2 hours, and the reason is written: some work was not in the list. That is more useful than "I am slow". The new range of slice 3 comes from that reason, not from fear, and its first estimate is still visible.

Two slices are little evidence. They are enough to doubt the other ranges, and not enough to calculate an exact correction.

## Common errors

Giving the low number to the client: people remember the number and forget the "if". Adding hours in silence "for safety": write the range and its reason. Counting 40 hours a week when you have 8: look at your calendar first. Waiting for the last week to say that it is late: in the example, the plan already warned after slice 2.

## Safety

Pressure of time is when protections disappear. Decide today, without hurry, what is never cut. Here it is the test of Q1, the limit on corrections and the record of who made them.

## Guided activity

1. In `docs/plan.md`, write a range for each slice of your plan that is still open. Beside each high number, name the problem that you imagined. Leave the columns for the real time and for what you learned, and fill them when each slice ends.
2. Now an invented situation. Six weeks remain until March 1, with 8 hours in each. The open slices are: 3 (record entries and withdrawals), 8 to 14; 4 (transfer), 4 to 8; 5 (set aside), 8 to 14; 6 (login and corrections), 8 to 14; 7 (deliver), 12 to 20. Does it fit? Which slices leave the delivery of March 1, and what does the shop do in the meantime?
3. Write the message to Marina about it, in at most five sentences.

Compare with the [answer](../answers/README.md#estimating-and-replanning). Then commit the folder `docs`: your plan is part of the project.

## Summary

Estimate in ranges, keep the first number beside the real one and use the difference. When the work does not fit, cut scope with the client, early and in writing. Your plan is ready, and the next module turns it into a design.

## Navigation

[Guide](../../../README.md) · [Previous: Issues and Milestones](../issues-and-milestones/README.md)
