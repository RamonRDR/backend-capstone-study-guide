# Mid-level Quiz

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Write your answers before you open the page of answers. Compare them exactly: a letter, true or false, or the text.

## Question 1

The sample data has 7 movements, all recorded before the service knew who did them, so their `user_id` is `NULL`. The table `users` has marina and ana. Someone wants to know how many movements were not made by marina. Which number does this query show?

```sql
SELECT count(*)
FROM movements AS m
LEFT JOIN users AS u ON u.id = m.user_id
WHERE u.username <> 'marina';
```

## Question 2

Someone reorganized the function that sells units, and now it begins with these lines. The function `reserve` still locks the balance before it writes a reservation. Everything runs in one transaction with the default level of PostgreSQL. What can go wrong?

```python
reserved = reserved_units(session, product, warehouse)
balance = locked_balance(session, product, warehouse)
after = rules.balance_after(balance, reserved, change, sku, code)
```

- **A.** Nothing: both reads are in the same transaction, so they see the same moment of the data.
- **B.** Two sales of one product block each other for ever, because the lock now comes second.
- **C.** Two simultaneous sales read the same balance, because the first line runs without a lock.
- **D.** A sale takes units that someone set aside while it was waiting for the lock of the balance.

## Question 3

This is the `upgrade` of a new migration of Stockhouse, which runs with its `migrations/env.py`. The last line fails, because the column does not exist. True or false: after the failure, PostgreSQL has neither the table `shelves` nor the number of this migration.

```python
def upgrade() -> None:
    op.execute("CREATE TABLE shelves (code text PRIMARY KEY)")
    op.execute("INSERT INTO shelves SELECT code FROM warehouses")
    op.execute("UPDATE shelves SET code = no_such_column")
```

- True
- False

## Question 4

Ana sells 5 cables with the key `till-2-0107`, and it works. Later, marina logs in at the same till, which by mistake sends the same body with the same key. In Stockhouse, the saved request includes the `id` of the person. What does marina receive?

- **A.** 201 with the saved answer of ana, because the key and the body are equal.
- **B.** 422, because the key belongs to a request that another person made.
- **C.** 201 with a new sale, because each person has a separate set of keys.
- **D.** 409, because the stock already changed after the first sale.

## Question 5

Marina changes a rule: a seller may release only the reservations that they made, and a manager may release any. Every private route already knows who is calling. Where does the new check go?

- **A.** In the declaration of the route, with a dependency that looks at the role.
- **B.** In the body of the request, which now also sends the author's name.
- **C.** In a rule that receives the person and the author read with the reservation.
- **D.** In the app of the sellers, which hides the button for the other ones.

## Question 6

A program of the shop was written last month against the contract of 1.0, and nobody will change it. It ignores fields and headers that it does not know. Which change can break it?

- **A.** In the answer of a sale, `balance` may be `null` during a count.
- **B.** In a new reservation, `reference` accepts 60 characters and not 40.
- **C.** In the list of products, `limit` accepts values up to 200 and not 100.
- **D.** In every answer, a new header says how long the service took.

## Question 7

Two branches passed the pipeline, each with a new migration: one is `0005`, the other is `0006`, and both have `down_revision = "0004"`. Both entered `main`, and now `alembic upgrade head` says that there are multiple heads. No database has run either of them. What is the best repair?

- **A.** Run `alembic downgrade 0004` and deliver only one of them in this version.
- **B.** Run the pipeline again, because the order of the two merges decided the result.
- **C.** Write `alembic upgrade 0006` in the delivery, because it is the largest number.
- **D.** Make `0006` come after `0005`, and test the two together with old data.

## Question 8

The table `movements` has 200,000 rows for 1,000 products, and the index `movements_by_product` on `product_id` and `id`, in this order. For which condition does this index avoid reading most of the table?

- **A.** `WHERE created_at >= '2026-05-01T00:00:00Z'`
- **B.** `WHERE product_id = 7 AND id < 90000 ORDER BY id DESC LIMIT 51`
- **C.** `WHERE product_id + 0 = 7 ORDER BY created_at`
- **D.** `WHERE warehouse_id = 2 ORDER BY created_at DESC LIMIT 51`

## Question 9

South has a balance of 25 switches, already without the ones that were delivered. The reservations of this product there are below. A manager sends a correction of -12, and the service refuses it. Which number is in the field `available` of the refusal?

```text
reference  quantity  state
ORDER-21         10  open
ORDER-22          4  released
ORDER-23          5  delivered
ORDER-24          6  open
```

## Question 10

A token stops working one hour after the login. PostgreSQL compares `expires_at` with its own clock. Which test proves this rule quickly, and gives the same result in every run?

- **A.** Change the life of a token to 1 second, wait 1 second and expect 401.
- **B.** Log in and check that `expires_in` in the answer is exactly 3600.
- **C.** Log in, move `expires_at` of its row to the past and expect 401.
- **D.** Replace the clock of Python with a false one that is an hour ahead.

## Question 11

Since a new monthly report began to run, sales receive 503 now and then. `GET /health` answers 200, and the log has this line. What do you do first?

```json
{"level": "warning", "event": "database unavailable", "reason": "connection failed: ... FATAL:  sorry, too many clients already"}
```

- **A.** Look in `pg_stat_activity` at who holds the connections and since when.
- **B.** Restart PostgreSQL, because it closes all the connections at once.
- **C.** Raise `max_connections`, because the message says that the limit is low.
- **D.** Check the password and the port in the address, because nobody can connect.

## Question 12

On the first day, three people will type the count of 4,000 products in one weekend. The team is not sure that it fits. Which experiment answers this risk with the least work?

- **A.** Load 4,000 invented rows with a script and measure how long it takes.
- **B.** Build the screen that imports a file, and see whether the team likes it.
- **C.** Ask one person to count and type 50 real products, with a clock.
- **D.** Ask the three people for an estimate, and add half to be safe.

---

[Guide](../../README.md) · [Answers](../../quizzes/mid/answers/README.md)
