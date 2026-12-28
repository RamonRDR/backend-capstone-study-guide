# Expiring Reservations

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Give reservations a time limit and return the stock once, even with simultaneous requests.

**Level:** Mid-level · **Time:** 5-8 hours · **Before:** [Testing Simultaneous Requests](../../modules/m06/testing-simultaneous-requests/README.md)

## Context

The first version left one thing out on purpose: "Automatic release of products set aside. Look at it again if forgotten reservations block sales". Now it happened. Marina writes: "On Saturday I had 12 lamps on the shelf and could sell none, because all of them were set aside for people who never came. Usually they come within two days. After that, the lamps should be free again by themselves."

"By themselves" is the difficult part. At a certain second something changes, and nobody sent a request. You decide **when the expiry happens** in your system. And at that same second, a customer may be at the counter with the money.

## Requirements

1. `POST /reservations` accepts an optional `hours`, a whole number from 1 to 168, and 48 when it is missing. Its answer and `GET /reservations/{id}` have a new field, `expires_at`.

2. When `expires_at` passes, the units are available at once: in both lists of products and balances, and for a sale, a transfer and a new reservation. It does not depend on a command that someone has to run. The history receives no line, because no unit moved.

3. From that moment, `GET /reservations/{id}` says `expired` in `state`. `deliver` and `release` answer 409, `/problems/reservation-closed`, with the same `state`, and change nothing.

4. When a delivery waits for the row of the reservation and the time passes meanwhile, the delivery is refused. What counts is the moment in which it gets the row, not the one in which it began to wait. In the same way, a sale that waits for the balance receives the units whose time passed meanwhile.

5. For the reports, `python -m app.expire` writes `expired` in the column `state` of the open reservations whose time has passed, and prints, for example, `3 reservations expired.` It calls `stock.expire_reservations(engine)`, which returns the number. Each reservation is counted once, and one that is being delivered at the same time is never overwritten.

6. The migration adds `reservations.expires_at`, never empty. The open reservations of today receive 48 hours from the moment of the migration, and so does a reservation that version 1.0 writes after it. While no row is `expired`, `downgrade` works and keeps every reservation.

7. Your tests are in `tests/test_expiry.py`, and none of them waits for time to pass. A decision record in `docs/decisions` compares at least three moments for the expiry, with the cost of each.

## Start

In a terminal with the environment and the two variables of your Stockhouse, from the folder of the guide:

```bash
python practice/exercise.py start m09/expiring-reservations ../expiring-reservations
cd ../expiring-reservations
git init
git add -A
git commit -m "chore: start the project"
```

To try it by hand, give the project a schema of its own, as you did with `lab` in [Rules in the Database](../../modules/m03/rules-in-the-database/README.md), so that its migrations never reach the data of your `my-stockhouse`. In Bash:

```bash
python tools/sql.py "CREATE SCHEMA expiry"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dexpiry"
python -m alembic upgrade head
python -m app.seed
```

In PowerShell, the second line is `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dexpiry"`. Copy `call.py` from your `my-stockhouse` to send requests. When you want to check your work, go back to the folder of the guide:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/expiring-reservations ../expiring-reservations
```

Write the decision record first. Then search `app/` for `OPEN`: each place that adds up what is set aside must change, and forgetting one gives a screen and a sale that disagree. To make the time pass in a test or by hand, change the row:

```bash
python tools/sql.py "UPDATE reservations SET expires_at = now() WHERE id = 1"
```

## What the checker sees

It changes `expires_at` in the rows and looks at every place where units appear or leave. For the requests that meet, it holds the row of the reservation or of the balance, asks PostgreSQL whether your request is waiting, and only then lets the time pass, so the order never depends on luck. It also migrates old data, writes a reservation as version 1.0 does, and goes back. At the end it runs `tests/test_expiry.py` and `tests/test_stock.py`.

It does not judge your decision record, nor whether the definition of "set aside" exists in one place or in four. It cannot tell you whether 48 hours is right for Marina. Use the rubric before the [solution](solution/README.md).

## Rubric

| Point | 0: missing | 1: with holes | 2: solid |
|---|---|---|---|
| Decision | Only the option that was chosen | Three options, without their costs | Three options, what each one shows when a job stops, and when to look at it again |
| One definition | The condition is copied, and one copy is different | It is copied in the same way everywhere | It has a name and one place |
| Meeting requests | Not considered | Protected, with a test that sleeps | Protected, with a test that decides the order and that you saw fail |
| Delivery | Old customers lose their units on the first day | Nobody loses units, and going back was not studied | The plan says until when it is possible to go back, and what closes the way |

## Extensions

1. The customer calls: "I am coming tomorrow, please wait". Add an operation that extends a reservation. What if it arrives one second too late?
2. Marina wants to call the people whose reservation ends today. What does the service need, and what should it not keep?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Defect from an Issue](../defect-from-an-issue/README.md) · [Next: Repeatable CSV Import](../repeatable-csv-import/README.md)
