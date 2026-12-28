# 0002. Keep the balance beside its history

**Status:** accepted, 2026-12-28

## Context

R2 asks for the balance at every sale, and R7 asks for an explanation of it. Q1 needs something that a transaction can lock.

## Options

1. Only the balance. Fast, and a wrong number has no explanation.
2. Only the history, and add it up at each read. Nothing can disagree, but every read gets slower, and there is no row to lock.
3. Both, changed in the same transaction.

## Decision

Option 3. `movements` is the truth, and `balances` is its sum, kept ready.

## Consequences

The two can disagree if some code changes only one. `queries/disagreements.sql` finds it, and a correct database returns no line. Nobody edits a movement: a mistake gets a new one, with the reason `correction`.
