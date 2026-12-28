# Acceptance criteria

One story, written with Marina. Each example becomes a test in a later milestone.

## Withdraw units for a sale (R3)

As a seller, I want to withdraw what I sold, so that the next seller sees the real number.

| Before | Action | Expected |
|---|---|---|
| North has 25 lamps | Withdraw 10 | Accepted. North has 15, and the history has one more line, with -10 |
| North has 25 lamps | Withdraw 25 | Accepted. North has 0 |
| North has 25 lamps | Withdraw 26 | Refused, and the answer says that 25 are available. North still has 25, and the history does not change |
| North has 25 lamps, 20 of them set aside | Withdraw 10 | Refused, and the answer says that 5 are available |
| Any number | Withdraw 0 or -5 | Refused, because the quantity must be at least 1 |
| North has 5 lamps | 20 sellers withdraw 1 at the same time | 5 accepted and 15 refused. North has 0 |
