# 5. Tests

## What each requirement has as proof

| Requirement | Test | Seen failing? |
|---|---|---|
| The rule | Two classes never share a room | |
| The rule, in the table | The table refuses an overlap even without the service | |
| The rule, two at once | Of two requests at once, one wins | Yes, with a deadlock |
| 2 | One class may begin when another ends, before or after | |
| Rooms are independent | The same hour in another room is free | |
| 3 and 4 | Cancelling gives the hour back and keeps who did it | |
| Refusals | A teacher does not cancel the class of another | |
| Refusals | A class outside the hours or the limits is refused, four cases | |
| Refusals | An unknown room is not found, and without a login nothing answers | |
| 5 | The day is the one of the school | |
| Delivery | A service without its database says so | |

The test of two at once does not depend on luck. It holds the row of the room, waits until both requests are blocked, and then lets them go. It passed 20 times in 20.

An empty cell says that I did not see that test fail. It is a debt, and the review says so.

## Result

    python -m pytest -q
    15 passed in 0.98s

With 96,576 classes in the table, the page of one day took 19 ms, the median of 50 requests on my machine.

## What no test covers

- Two people who cancel the same class at the same moment. The first name stays, by reading the code.
- A network that falls after the booking and before the answer. The person sees their own name in the refusal, and that is acceptable in this version.
- A phone. Nobody opened the page of the day on a small screen, because there is no page yet, only the API.
