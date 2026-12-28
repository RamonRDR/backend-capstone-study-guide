# Challenges

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Each challenge starts in a new folder, with a complete Stockhouse that has the problem. Run the commands from the folder of the guide, with the environment and the two variables of your Stockhouse. Change the files, run the checker and only then open the solution. Your names and your text may be different. Passing the checker does not prove that the work is perfect.

## 1. The same code twice

**Junior** · **Difficulty:** foundational · 20 minutes

Marina typed a new warehouse with the code `NORTH`, which already exists, and the screen said that the service failed. A colleague had just changed `add_warehouse`, because "the code should not be checked in two ways". Repair the function.

- A code that already exists is refused with 409 and the type `/problems/already-exists`.
- The refusal changes nothing: the warehouse that was already there keeps its name.
- Two warehouses may have the same name, because only the code never repeats.

```bash
python practice/exercise.py start m11/the-same-code-twice ../the-same-code-twice
```

**Files that change:** `app/catalog.py`

```bash
python practice/exercise.py check m11/the-same-code-twice ../the-same-code-twice
```

**Lessons:** [Rules in the Database](../modules/m03/rules-in-the-database/README.md), [The First Complete Slice](../modules/m04/first-complete-slice/README.md), [One Error Format](../modules/m02/one-error-format/README.md)

## 2. What stopped selling

**Junior** · **Difficulty:** foundational · 25 minutes

Marina wants to make a small promotion with what is standing still: "which products are on the shelves and were not sold since November 25?". A colleague wrote the query, and she stopped at the first line: it says 50 lamps, and she counted 25. Repair the query. It returns three columns: `sku`, `quantity` and `last_sale`.

- `quantity` is the sum of the units in all the warehouses. A product without units does not appear.
- A product appears when its last sale is before `2026-11-25T00:00:00Z`, or when it was never sold.
- `last_sale` is the day of the last sale in UTC, as a text such as `2026-11-20`, or `NULL` when there is none.
- Only the reason `sale` is a sale.
- The products that were never sold come first. Then comes the oldest sale, and the `sku` decides a tie.

```bash
python practice/exercise.py start m11/what-stopped-selling ../what-stopped-selling
```

**Files that change:** `queries/what-stopped-selling.sql`

```bash
python practice/exercise.py check m11/what-stopped-selling ../what-stopped-selling
```

**Lessons:** [Queries for Real Questions](../modules/m03/queries-for-real-questions/README.md), [Balance and History](../modules/m03/balance-and-history/README.md)

## 3. The shelf with a limit

**Junior** · **Difficulty:** intermediate · 25 minutes

The security review of 1.0 left one item open: after many large purchases, a balance does not fit in its column any more, and the service answers 500. The team decided that one balance holds up to 2000000000 units. A colleague began the work, with a new refusal called `TooManyUnits`, and the limit still stops nobody. Finish it.

- Whatever would leave a balance above the limit is refused: a purchase, a correction or the destination of a transfer.
- The refusal has the status 409, the type `/problems/too-many-units` and a field `limit` with the number 2000000000.
- A refused operation changes nothing, on either side of a transfer.
- The last place can be used, and a full warehouse can still sell.

```bash
python practice/exercise.py start m11/the-shelf-with-a-limit ../the-shelf-with-a-limit
```

**Files that change:** `app/errors.py`, `app/rules.py`

```bash
python practice/exercise.py check m11/the-shelf-with-a-limit ../the-shelf-with-a-limit
```

**Lessons:** [Business Rules in One Place](../modules/m04/business-rules-in-one-place/README.md), [One Error Format](../modules/m02/one-error-format/README.md), [Limiting What Comes In](../modules/m05/limiting-input/README.md)

## 4. Tests that notice nothing

**Junior** · **Difficulty:** intermediate · 30 minutes

Someone proud of a green suite wrote four tests about transfers. All of them pass. They also pass when the service loses a lamp on the way. Repair the tests, and do not change the service, which is right.

Your tests must pass with the service as it is, and at least one of them must fail when one of these promises is broken:

- What leaves one warehouse is exactly what enters the other one.
- `origin_balance` and `destination_balance` say the balance of the right warehouse.
- The history receives two lines with the reason `transfer`, one for each warehouse.
- A transfer from a warehouse to itself is refused with 422.

The checker plants one defect at a time in a copy, runs your file and tells which defects your tests do not notice.

```bash
python practice/exercise.py start m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Files that change:** `tests/test_transfers.py`

```bash
python practice/exercise.py check m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Lessons:** [Judging the Suite](../modules/m06/judging-the-suite/README.md), [A Test Plan by Risk](../modules/m06/a-test-plan-by-risk/README.md), [Transfers and Transactions](../modules/m04/transfers-and-transactions/README.md)

## 5. The history of one warehouse

**Mid-level** · **Difficulty:** intermediate · 30 minutes

`GET /products/{sku}/movements` received an optional parameter, `warehouse`. It works on the machine of whoever wrote it. In the shop, the screen of North opens empty, although North sold lamps last week, and a button "next page" waits below the empty page. Repair the list.

- With `warehouse`, every page brings only movements of that warehouse, the newest first. Each page is full until the last one, and `next` is `null` in the last one.
- A client that follows `next` with the same `warehouse` reads each movement once.
- A warehouse that exists and has no movement gives an empty list. A code that does not exist is a 404.
- A code with a wrong format, such as `north`, is a 422, as in the other operations.
- Without the parameter, nothing changes.
- `contract.json` promises the new parameter. When the code is ready, save the promise with `python tools/contract.py save`.

```bash
python practice/exercise.py start m11/the-history-of-one-warehouse ../the-history-of-one-warehouse
```

**Files that change:** `app/catalog.py`, `app/routes.py`, `contract.json`

```bash
python practice/exercise.py check m11/the-history-of-one-warehouse ../the-history-of-one-warehouse
```

**Lessons:** [Lists and Reports](../modules/m04/lists-and-reports/README.md), [Contract and Compatibility](../modules/m02/contract-and-compatibility/README.md), [Testing the Contract](../modules/m06/testing-the-contract/README.md)

## 6. The forgotten password

**Mid-level** · **Difficulty:** intermediate · 30 minutes

Ana forgot the password, and in 1.0 an account like that cannot be recovered. The command `python -m app.users password ana` now exists: it reads the new password as `add` does, and calls `change_password(engine, username, password)`. It worked in the first try, so someone wants to deliver it today. Review the function as if someone had stolen the old password of Ana, and repair it.

- After the change, the new password opens and the old one does not.
- Every token that this person already had stops working. The other people notice nothing.
- A password with fewer than 12 characters and a name that does not exist are refused as `add` refuses, with `SystemExit`, and nothing changes.
- The password of a disabled person may change, and the person stays disabled.

```bash
python practice/exercise.py start m11/the-forgotten-password ../the-forgotten-password
```

**Files that change:** `app/users.py`

```bash
python practice/exercise.py check m11/the-forgotten-password ../the-forgotten-password
```

**Lessons:** [Adding Login to the Service](../modules/m05/adding-login/README.md), [Secrets of the Service](../modules/m05/secrets-of-the-service/README.md), [Closing Version 1.0.0](../modules/m08/closing-version-one/README.md)

## 7. The second delivery

**Mid-level** · **Difficulty:** intermediate · 35 minutes

A till sends "deliver", the connection drops, and the till sends "deliver" again. In 1.0 the second answer is 409, and the seller thinks that something went wrong. The team wants a repetition to give the same good answer, for release and for deliver. Someone changed `close_reservation`, and now the answer is good and the stock is not: the lamps leave twice. Repair the function.

- The same action on a reservation that is already in that state answers 200, with the same body as the first time.
- The stock changes once, the history receives one line, and the reservation keeps the person who really closed it.
- The other action is still refused with 409 and the `state`: what was released cannot be delivered.
- All of this is also true when two requests arrive together.

Two old tests of the suite, about a reservation that closes once and about twenty deliveries, still ask for 409 in a repetition. They describe the old decision, so it is right that they fail.

```bash
python practice/exercise.py start m11/the-second-delivery ../the-second-delivery
```

**Files that change:** `app/stock.py`

```bash
python practice/exercise.py check m11/the-second-delivery ../the-second-delivery
```

**Lessons:** [Reservations](../modules/m04/reservations/README.md), [Safe Retries](../modules/m04/safe-retries/README.md), [Simultaneous Requests](../modules/m04/simultaneous-requests/README.md), [Testing Simultaneous Requests](../modules/m06/testing-simultaneous-requests/README.md)

## 8. Counting the shelf

**Mid-level** · **Difficulty:** intermediate · 40 minutes

Once a month Marina counts the shelves. She looks at the screen, walks to the shelf, counts, comes back and types what she found. Last month a sale happened while she was counting, and the count erased it. The function is `record_count(engine, person, sku, warehouse, counted, seen)`, where `seen` is the balance that was on the screen when she began. Repair it, and create the refusal `BalanceChanged` beside the others. The route comes later, in another issue.

- When the balance is still `seen`, the difference becomes one movement `correction`, with its author. The function returns `sku`, `warehouse`, `change` and `balance`.
- When the balance is not `seen` any more, it raises `BalanceChanged`, whose `extra` carries only `balance`, with the number of now. Nothing changes. This is also true for a sale that ends while the count waits for it.
- When the count is equal to the balance, `change` is 0 and nothing is recorded.
- A shelf that never had the product can be counted, with `seen` equal to 0.
- As in any correction, only a manager may do it, and units set aside cannot disappear: the refusal is `NotEnoughUnits`.
- A negative count is an `InvalidRequest` about the field `counted`.

```bash
python practice/exercise.py start m11/counting-the-shelf ../counting-the-shelf
```

**Files that change:** `app/rules.py`, `app/stock.py`

```bash
python practice/exercise.py check m11/counting-the-shelf ../counting-the-shelf
```

**Lessons:** [Simultaneous Requests](../modules/m04/simultaneous-requests/README.md), [Business Rules in One Place](../modules/m04/business-rules-in-one-place/README.md), [Balance and History](../modules/m03/balance-and-history/README.md), [Permission on Each Operation](../modules/m05/permission-on-each-operation/README.md)

## 9. An order with many lines

**Senior** · **Difficulty:** advanced · 40 minutes

A customer buys lamps, cables and switches in one order. Today the function `sell_order(engine, person, warehouse, lines, key=None)` sells line by line, and an order stopped in the middle: the lamps left, and the cables were refused. Each line is a dictionary with `sku` and `quantity`. Write the function again, using what the module already has. The route comes later.

- Every line is sold, or none is. The refusal of a line is the refusal of the order, with the same exceptions as a sale.
- Lines with the same product are one sale, with one movement for the sum.
- The answer has `warehouse` and `lines`. Each item has `sku`, `quantity` and `balance`, and the items come in the order of the `sku`.
- `key` works as in the other operations. The same products and quantities in another order of lines are the same request.
- An order without lines is an `InvalidRequest` about the field `lines`, and each line needs at least 1 unit.
- The rows are locked in the order of the `sku`, whatever the order of the request, so that two orders never wait for each other.

```bash
python practice/exercise.py start m11/an-order-with-many-lines ../an-order-with-many-lines
```

**Files that change:** `app/stock.py`

```bash
python practice/exercise.py check m11/an-order-with-many-lines ../an-order-with-many-lines
```

**Lessons:** [Transfers and Transactions](../modules/m04/transfers-and-transactions/README.md), [Safe Retries](../modules/m04/safe-retries/README.md), [Simultaneous Requests](../modules/m04/simultaneous-requests/README.md)

## 10. Products without a name

**Senior** · **Difficulty:** advanced · 40 minutes

Some products print a label without a name: the name is empty, or has only spaces. The team wants the database to refuse them from now on, with a constraint called `products_name_has_text`. Migration 0005 is written, and it passes on an empty database. In a copy of the real one, it lost products and changed names that were right. Repair the migration, and close the door by which such names enter.

- No product disappears, with or without a history.
- A product whose name is empty or has only spaces receives its own `sku` as the name.
- Every other name stays exactly as someone wrote it, also with spaces at the ends.
- After the migration, the database refuses an empty name and a name made only of spaces.
- Going back to 0004 removes the rule and changes no name.
- `POST /products` answers 422 for such a name and points to the field `name`. A product with a normal name enters as before.

```bash
python practice/exercise.py start m11/products-without-a-name ../products-without-a-name
```

**Files that change:** `app/schemas.py`, `migrations/versions/0005_products_have_a_name.py`

```bash
python practice/exercise.py check m11/products-without-a-name ../products-without-a-name
```

**Lessons:** [Testing Migrations](../modules/m06/testing-migrations/README.md), [Rules in the Database](../modules/m03/rules-in-the-database/README.md), [When to Migrate](../modules/m07/when-to-migrate/README.md), [Limiting What Comes In](../modules/m05/limiting-input/README.md)

## 11. Waiting with a limit

**Senior** · **Difficulty:** advanced · 45 minutes

Someone opened a transaction by hand, locked one balance and went to lunch. Every sale of that product waited, one connection each, until nothing answered any more. The team wants a limit for the time that a request waits for a lock, in the setting `STOCKHOUSE_LOCK_SECONDS`. The code exists, and it does not survive a normal day: the limit disappears after the first refused request, a strange value is accepted, and a migration gave up while it waited for its turn. Repair the settings and `build_engine(url, lock_seconds=None)`.

- `Settings` has the field `lock_seconds`. The value is a whole number from 1 to 60, and it is 5 when the variable is missing.
- Any other value, also an empty text, stops the service at the start with a `RuntimeError` that names the variable.
- A request that waits longer than the limit answers 503, with the type `/problems/unavailable`, and changes nothing.
- The limit holds in every transaction, also after one that was undone.
- The address may already have `options`, as the one of the tests has. They continue to work.
- `build_engine(url)`, which the migrations use, has no limit of its own.

```bash
python practice/exercise.py start m11/waiting-with-a-limit ../waiting-with-a-limit
```

**Files that change:** `app/database.py`, `app/settings.py`

```bash
python practice/exercise.py check m11/waiting-with-a-limit ../waiting-with-a-limit
```

**Lessons:** [Configuration per Environment](../modules/m07/configuration-per-environment/README.md), [Simultaneous Requests](../modules/m04/simultaneous-requests/README.md), [When to Migrate](../modules/m07/when-to-migrate/README.md), [Diagnosing a Failure](../modules/m08/diagnosing-a-failure/README.md)

## 12. Causes in the log

**Senior** · **Difficulty:** advanced · 40 minutes

After a bad morning, the log has thousands of lines, and Marina asks how many people were stopped and why. `causes(lines)` receives the lines of the log and returns one dictionary for each cause. It works with one request at a time. With the file of the real morning it stops, and when it does not stop, it blames the wrong cause. Repair it.

- A failure is a line `request` with a status from 500 on. A refusal is not a failure.
- The cause comes from the line with the same number in `request`: for `defect`, the text `KeyError at routes.py:98` joins `error` and `where`; for `database unavailable`, it is the `reason`. When there is no such line, the cause is `status 503`, with the real status.
- Each dictionary has `cause`, `requests`, `people` (how many different values of `user`), `routes` (sorted, each one once), `first` and `last` (the oldest and the newest `time` of these requests).
- The cause with more requests comes first, and the older `first` decides a tie.
- The file joins the output of several copies, so requests are mixed and the lines may be in any order. Lines that the service did not write are ignored.

```bash
python practice/exercise.py start m11/causes-in-the-log ../causes-in-the-log
```

**Files that change:** `tools/causes.py`

```bash
python practice/exercise.py check m11/causes-in-the-log ../causes-in-the-log
```

**Lessons:** [Logs That Answer Questions](../modules/m08/logs-that-answer-questions/README.md), [Diagnosing a Failure](../modules/m08/diagnosing-a-failure/README.md)

---

[Guide](../README.md) · [Answers](../challenges/answers/README.md)
