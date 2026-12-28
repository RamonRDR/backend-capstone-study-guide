# Plan

## Risks, in order

| Risk | Chance | Loss | Answer |
|---|---|---|---|
| Two simultaneous sales pass through the same units | High: it already happened | High | An experiment in the first week, and the test of Q1 before anything depends on it |
| The balance and its history disagree | Medium | High | Both change in one transaction, and a query looks for disagreements |
| The first count is typed wrong | High | Medium | Corrections by a manager, with a record of who did it |
| Marina sees the service only at the end | Medium | High | A demonstration at the end of each milestone |

## Slices

Each one goes from the request to the database and can be shown to Marina.

| Order | Slice | Requirements | Milestone |
|---:|---|---|---|
| 1 | The service starts, reaches the database and says so | Q4 | 0.1 |
| 2 | The tables exist, with sample data and the questions of the client answered | R1, R2, R7 | 0.2 |
| 3 | Record an entry and a withdrawal | R3, Q1 | 0.3 |
| 4 | Transfer between warehouses | R4 | 0.3 |
| 5 | Set aside, release and deliver | R5, Q2 | 0.3 |
| 6 | Log in, limit corrections and record who did it | R6 | 0.4 |
| 7 | Prove the rules, package and deliver | Q3 | 0.5 to 1.0 |

## Estimates

In hours of work, as a range. These numbers are an example; write your own. The real time enters when the slice ends, and the old numbers stay.

| Slice | First estimate | Real | What we learned |
|---:|---|---:|---|
| 1 | 3 to 6 | 5 | Preparing PostgreSQL took longer than the code |
| 2 | 6 to 12 | 14 | The index and the check of the history were not in the estimate |
| 3 | 6 to 10 | | Changed to 8 to 14 after slice 2 |
