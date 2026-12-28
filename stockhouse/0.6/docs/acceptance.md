# Acceptance criteria

Written with Marina. Each example is a test in `tests/test_stock.py`, `tests/test_access.py` or `tests/test_simultaneous.py`.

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

## Move units between warehouses (R4)

As a seller, I want to move boxes between warehouses, so that both numbers are right when the truck leaves.

| Before | Action | Expected |
|---|---|---|
| North has 25 lamps and South has 0 | Move 10 to South | Accepted. North has 15 and South has 10, and each one has a new line in its history |
| The same | Move 26 to South | Refused, and the answer says that 25 are available. Neither side changes |
| The same | Move 10 to a warehouse that does not exist | Refused, and the answer says that the warehouse was not found. North still has 25 |
| The same | Move 10 from North to North | Refused, because the destination must be another warehouse |

## Set units aside (R5)

As a seller, I want to set units aside for an order, so that nobody sells them before the customer comes.

| Before | Action | Expected |
|---|---|---|
| North has 25 lamps | Set 20 aside | Accepted. North has 25, and 5 are available. The history does not change |
| 20 of the 25 are set aside | Set 10 more aside | Refused, and the answer says that 5 are available |
| The same | Release the 20 | North has 25, all available. The history does not change |
| The same | Deliver the 20 | North has 5, all available, and the history has a sale of 20 |
| The 20 were already delivered | Deliver or release them again | Refused, and the answer says that they were delivered. Nothing changes |

## Send the same request again (Q2)

As a seller, I want to press the button again when the network fails, so that I do not have to guess whether it worked.

| Before | Action | Expected |
|---|---|---|
| North has 25 lamps | Sell 10 twice with the same key | Both answers are the same. North has 15, and the history has one more line |
| The same | Sell 10, and then 9 with the same key | The second one is refused, because the key belongs to another request |
| The same | Sell 26 with a key, buy 1 and send the first request again | The first one is refused, and the last one is accepted: a refusal does not use the key |

## Correct a wrong number (R6)

As a manager, I want to correct a balance and see who changed it, so that a wrong number has an explanation.

| Before | Action | Expected |
|---|---|---|
| North has 25 lamps | Nobody is logged in, and a sale arrives | Refused. North still has 25 |
| The same | A seller corrects by -1 | Refused, and the answer says that only a manager may do it |
| The same | A manager corrects by -1 | Accepted. North has 24, and the history says who did it |
| After that correction | A seller reads the history | The correction is there, without the name |
