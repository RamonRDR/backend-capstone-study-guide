# Closing 1.0

What was asked, compared with what was delivered. Nothing here is hidden in "future work".

## Requirements

| ID | Delivered | Proof |
|---|---|---|
| R1 | Yes | `test_catalog.py` |
| R2 | Yes | `GET /products/{sku}/balances`, `test_catalog.py` |
| R3 | Yes | `test_rules.py`, `test_stock.py` |
| R4 | Yes | `test_stock.py` |
| R5 | Yes | `test_stock.py` |
| R6 | Yes | `test_access.py` |
| R7 | Yes | `queries/disagreements.sql` after each test of the stock |
| Q1 | Yes | `test_simultaneous.py` |
| Q2 | Yes | `test_stock.py` |
| Q3 | Partly | The author followed the README on a clean copy. Someone who never saw the project still has to try it |
| Q4 | Yes | The checker stops the database and starts it again |

## What changed from the first plan

| First plan | What happened | Why |
|---|---|---|
| Record products only with the sample data | `POST /products` and `POST /warehouses` | Nobody had asked how the first product enters |
| Withdraw from the balance | Withdraw from what is available | Units set aside were being sold |
| No login in the first version of the plan of slices | Login in 0.4 | R6 cannot be true without it |

## What is missing, and until when it can wait

| Missing | Who feels it | Before what |
|---|---|---|
| HTTPS | Everyone, as soon as another machine connects | Before the service leaves this machine |
| A limit of wrong logins | Whoever has a weak password, and everyone when many arrive together | The same moment |
| A command that changes a forgotten password | Whoever forgets it: today the account cannot be recovered | The first day with real people |
| A 503 that knows whether the change was recorded | Whoever loses the connection at the exact moment of the commit: the answer says "Nothing was changed", and it may be wrong | The first week of real use. Until then, repeating with the same `Idempotency-Key` is safe |
| A daily copy that runs by itself | Marina, on the day of a broken disk | The first week of real use |
| The app and the charts | The sellers | After the first month, with the list in use |

## What we would do in another way

- Write the test with 20 simultaneous requests before the first sale, and not after it.
- Try the instructions in an empty folder at each milestone. At the end, too many steps were missing at once.
