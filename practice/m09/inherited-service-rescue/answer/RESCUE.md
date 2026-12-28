# Rescue plan

Written before the first correction, and updated once, when the review of the settings found line 3.

## What I ran and what I saw

- The suite: everything passes, with four tests for the new part. They check only that an answer arrives. In `app/settings.py`, `compare=False` hides `debug` from the tests of the settings.
- `git log`: no history of the previous team. Nobody can be asked.
- Each new operation by hand, once right and once wrong. A return of a sale that does not exist answers 201.
- The migrations on an empty database, and then with one return in the table. The second time, 0006 stops.
- `queries/disagreements.sql` on a copy of the data of the shop.

## What I found, in order of risk

| Order | What is wrong | Who loses, and what | Can it be undone? | Evidence |
|---:|---|---|---|---|
| 1 | `GET /people` gives the hash of every password to any seller | Everyone, their password | No: what was read stays read | One request as ana |
| 2 | A return may bring back more than was sold, in parts or at the same time, and also from a purchase | Marina, the stock and the money | With corrections, one by one | Two returns of the same sale |
| 3 | Without `STOCKHOUSE_DEBUG`, an error tells the client what happened inside | Everyone, details of the service | No | An error in a copy with the settings of the shop |
| 4 | The search writes the text of the client inside the SQL | Everyone: today an error, and it opens the database to who knows how | No | The name of a product with an apostrophe |
| 5 | The return and the balance are two transactions, and every error answers 201 | Marina: units that never entered, and a seller who believes they did | Yes, comparing two tables | A return whose second part fails |
| 6 | The note of the customer goes to the log | The customer, personal data | By deleting old logs | One line of the log |
| 7 | Migration 0006 stops when there are returns | The delivery of everything above | Yes: nothing was changed | An upgrade with one row |
| 8 | The list of returns makes two queries for each line, without a limit | Whoever opens it, time | Yes | The queries counted with 1 and with 6 returns |

The migration is seventh by the damage and first in the work: without it, no correction reaches the shop.

## What happens today, before any correction

1. Close `/people` and `/returns` at the proxy, or stop the version with them. The shop writes returns on paper, as it did before.
2. Copy the database.
3. Ask everyone for a new password, and end the open tokens. Do it after `/people` is closed, not before.
4. Tell Marina what was visible, since when, and what we do not know: the log has no body, but it says which users called `/people`.

## What I leave as it is, and why

- `recorded` is now always `true`. Removing it would break whoever reads it, and it costs nothing.
- The search reads the whole table. With a few thousand products nobody feels it. Measure first.
- `app/people.py` and `app/users.py` could be one file. It would be a nicer name and no less risk.
- The limit of wrong logins and HTTPS were already open in `docs/security.md`. They stay first for the next week.
- I did not write the module again. It has two operations that people already use, and each correction has a test.

## Data that is already wrong

- Returns without units: `SELECT r.id FROM returns AS r LEFT JOIN movements AS m ON m.reason = 'return' AND m.change = r.quantity AND m.created_at BETWEEN r.created_at AND r.created_at + interval '1 minute' WHERE m.id IS NULL`. It finds candidates, not proofs. A person compares them with the shelf, and a manager corrects.
- Sales with too much returned: `SELECT movement_id, sum(quantity) FROM returns GROUP BY movement_id`, compared with the sale. The same.
- Logs with notes: delete the files from before the correction, after the date is written down.
