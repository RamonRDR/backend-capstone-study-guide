# 4. Plan

## Slices

Each line ends with something that works, from the request to the table.

| Order | At the end, the person can | Proof |
|---:|---|---|
| 1 | Book a room, and be refused when it is occupied | The test of the overlap, and the one of two at once |
| 2 | See the day | A class at 21:00 appears in the right day |
| 3 | Log in, and cancel with the right rules | A colleague receives 403, and the class is still there |
| 4 | Use it in the school | A copy of the data was restored, and `/ready` says 503 without the database |
| 5 | Watch the demonstration | One rehearsal with the clock |

The login is third, and not first. Until then the service runs only on my machine, with invented names.

## The biggest risk, and how I look at it first

I had never used an exclusion constraint. So the first slice is the difficult one, and not the easy one. If it had not worked, I would have changed the design in the first days, with little to throw away.

## What I cut first if the time ends

1. The length in steps of 15 minutes. Any length would do.
2. Cancelling by the teacher. The coordinator can do it for everyone.

The rule, the login and the copy of the data are never cut. Without one of them there is no delivery, only a delay.
