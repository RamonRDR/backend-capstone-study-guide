# 2. Requirements

## The rule that can never be broken

Two classes never occupy the same room at the same time.

## What each person can do

| Number | Who | Can | Example with real values |
|---:|---|---|---|
| 1 | Teacher | Book a room, with a beginning and a number of minutes | Lia, drums, 5 March, 15:00, 60 minutes |
| 2 | Teacher | Begin when another class ends | Bruno, drums, 16:00, on the same day |
| 3 | Teacher | Cancel their own class | Lia cancels, and 15:00 is free again |
| 4 | Coordinator | Cancel any class, and the service keeps who did it | Tomás cancels the class of Lia |
| 5 | Both | See one day, room by room, in the time of the school | 5 March: drums, 16:00 to 17:00, Bruno |

## What is refused, and what the person reads

| Case | Answer |
|---|---|
| The room is occupied, even for one minute | 409, "lia has the room until 16:00." |
| Before 8:00, after 22:00, or a length that is not 15 to 180 minutes in steps of 15 | 422, with the reason |
| A room that does not exist | 404 |
| Cancelling the class of another person | 403 |
| Nobody logged in | 401, also for reading |

## Qualities, with a number

- Ten rooms with 12 classes a day are less than 45,000 classes in a year. The page of the day answers in less than 200 ms with two years of them.
- At most one day of bookings can be lost, and the school can be working again in one hour.
- The service keeps the name of who teaches, and nothing about the students.

## What is not in this version

- **Payments.** Nobody has a problem with them today, and an error there costs much more than an error here.
- **Bookings by students.** Tomás said that they never did it.
- **Classes that repeat every week.** This one will be missed. It comes second, because it needs an answer to "what if one of the weeks is occupied?".
- **Reports.** The data is kept, so that they can be made later.
