# Choosing Between Options

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Compare two designs by the requirements they serve and by the cost of changing later

## Prerequisites

[Layers and Dependencies](../layers-and-dependencies/README.md), and your `docs/requirements.md`. This lesson needs only paper.

## Concepts

"Which design is better?" has no answer. Better for what? Two questions make the comparison useful:

1. **Which requirements does each one serve?** Use the list that you wrote in M01, with its numbers. An advantage that serves no requirement does not count.
2. **If I am wrong, what does it cost to change later?** Some choices are undone in one afternoon. Others lose something that never comes back, almost always data.

The second question also says how long to think. If the change is cheap, choose the simplest option and go on. Keep the long comparison for what is expensive to undo: the data, the contract with clients and the direction of the layers.

## Examples

The balance is the heart of Stockhouse, and there are two obvious ways to keep it. In an invented case, North buys 40 lamps and sells 15:

```text
A. Only the number        B. Only the history
   LAMP  NORTH  25           LAMP  NORTH  +40  purchase
                             LAMP  NORTH  -15  sale
```

Now the comparison, one requirement in each row:

| Requirement | A. Only the number | B. Only the history |
|---|---|---|
| R2, say the balance | Read one row | Add up every line, and there are more each month |
| Q1, 20 sellers at the same time | There is a row that the database can lock | There is no row for the balance, only the ones of the history |
| R7, explain the balance | Not possible | It is the explanation |
| Cost of changing later | The past is lost: nobody can create the lines that were not recorded | Low: add everything up once and keep the result |

## Expected results

A fails R7, and its mistake cannot be repaired. B serves R7, but makes Q1 and R2 harder. When each option fails something that you need, look for a third one: keep both. A withdrawal adds a line to the history and changes the number, together or not at all.

The third option also has a price. The same fact is now in two places, and they can disagree if some code changes only one. So the choice brings two duties: the history is the truth, and something must look for disagreements. M03 builds that check.

## Common errors

Comparing the option that you like with a bad one: an unfair comparison convinces nobody who reads it later. Giving points from 1 to 5 and adding them up: a failed requirement disappears inside the average. Choosing the option that "scales" when no requirement asks for it.

## Safety

Include in the comparison what each design keeps about people. A history also says when each person worked and sold. Record what a requirement asks for, such as who corrected a balance in R6, and nothing "just in case".

## Guided activity

Now another choice. A customer asks Lumen to set 20 lamps aside, and North has 25. Two designs:

- **A.** Subtract them at once. The balance becomes 5, with a line of -20 in the history. If the customer gives up, add a line of +20.
- **B.** Leave the balance at 25 and record a reservation of 20. What can be sold is the difference, 5.

Build the table for R2, R3, R5 and R7, and add the row about the cost of changing later. Then choose one, and write what your choice makes harder. Keep the table: decisions like this one get a page in the next lesson. Compare with the [answer](../answers/README.md#choosing-between-options).

## Summary

Compare by requirement and by the cost of being wrong. If both options fail something important, look for a third one, and say what it costs.

## Navigation

[Guide](../../../README.md) · [Previous: Layers and Dependencies](../layers-and-dependencies/README.md) · [Next: Decision Records](../decision-records/README.md)
