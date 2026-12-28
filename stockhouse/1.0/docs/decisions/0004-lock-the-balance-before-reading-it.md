# 0004. Lock the balance before reading it

**Status:** accepted, 2026-12-28

## Context

The experiment of the first week sold 20 units when there were 5: each seller read the same balance before anyone wrote. Q1 asks for exactly 5 accepted sales, and the rule also needs the units that are set aside, which are in another table.

## Options

1. Read, decide and write without a lock. The rule of the table still stops a negative balance, but not a lost sale nor units that were set aside.
2. One `UPDATE` with the condition inside, `quantity = quantity - 1 WHERE quantity >= 1`. It is short and safe for one row, but the condition would also have to add up the reservations, and the rule would live in the SQL.
3. The `SERIALIZABLE` level. PostgreSQL finds the conflict and refuses one side, and every operation needs code to try again.
4. `SELECT ... FOR UPDATE` on the row of the balance, and then the rule.

## Decision

Option 4. Whoever changes what is available, a movement, a transfer or a new reservation, first locks the row of the balance. The rule stays in Python, where it can be tested alone.

## Consequences

Requests for the same product in the same warehouse wait for each other, so the transaction must be short and must never wait for a person or for another service. A transfer locks two rows, always in the order of the codes, so that two opposite transfers do not block each other. A new function that forgets the lock breaks Q1, and only a test with simultaneous requests notices. If one product becomes so busy that the queue hurts, look at option 2 again.
