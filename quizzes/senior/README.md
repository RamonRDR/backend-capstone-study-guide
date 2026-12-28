# Senior Quiz

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Write your answers before you open the page of answers. Compare them exactly: a letter, true or false, or the text.

## Question 1

Four copies of the service run behind one address. To relieve PostgreSQL, someone proposes that each copy keep the available quantity of each product in its own memory for 30 seconds. Where is this acceptable?

- **A.** In the list and in the sale, because the `CHECK` of the table stops any balance below zero.
- **B.** Only in the list, if Marina accepts an old number, while the sale still reads the locked row.
- **C.** In the list and in the sale, if each copy erases its number after every sale that it records.
- **D.** Nowhere, because a number kept outside the database can never be shown to a person.

## Question 2

A large table has old rows that break a new rule. True or false: after the command below, PostgreSQL also accepts new rows that break the rule, until someone runs `VALIDATE CONSTRAINT`.

```sql
ALTER TABLE shelf ADD CONSTRAINT not_below_zero CHECK (units >= 0) NOT VALID;
```

- True
- False

## Question 3

North has 25 lamps. Two people sell 10 at the same moment, each with the same single `UPDATE` in its own transaction, in the default level of PostgreSQL. The second one waits, because the first one holds the row. Which quantity does the second `UPDATE` return after the first commit?

```sql
UPDATE balances SET quantity = quantity - 10
WHERE product_id = 1 AND warehouse_id = 1 AND quantity >= 10
RETURNING quantity;
```

## Question 4

Marina decides that, one year after a person leaves Lumen, their name must not appear any more. She still wants to know which movements were made by the same person. The history points to `users` by `user_id`. Which change gives her both?

- **A.** Delete the row of the person in `users`, with the option that also deletes what points to it.
- **B.** Put `NULL` in the `user_id` of the person's movements, and then delete the row in `users`.
- **C.** Point the movements of everyone who left to one shared user, called `former`.
- **D.** Keep the row and its `id`, and replace the `username` with a neutral one, such as `former-7`.

## Question 5

A migration fills a new column in 3 million movements with one `UPDATE`. Its test starts from the older version, with 5 rows, and passes. The shop will keep selling during the migration. Which risk does this test not show?

- **A.** How long the locks last, and which requests wait meanwhile.
- **B.** Whether the old rows keep their values after the change.
- **C.** Whether the new column has the type that the models describe.
- **D.** Whether half of the rows stay changed when the `UPDATE` fails.

## Question 6

In a release, one job builds the image, starts it and tests it. The next job builds again from the same commit, with the base and the packages pinned, and publishes that second image. Everything is green. What is still not proven?

- **A.** That the packages of the second image have the versions that the team chose.
- **B.** Nothing: the same commit with pinned parts gives the same image, byte by byte.
- **C.** That the image which was published starts, because nobody ever ran that one.
- **D.** That the code inside the second image is the one of the commit with the tag.

## Question 7

After each sale, the accounting program of Lumen must receive a message by HTTP. A sale must never be lost there, even if one of the two programs stops. The accounting accepts repeated messages with the same number. Which design keeps this promise?

- **A.** Call the accounting inside the transaction of the sale, with a timeout of 2 seconds.
- **B.** Write the message in a table with the sale, and let another process send it until it works.
- **C.** Call the accounting right after the commit, because by then the sale is certain.
- **D.** Start a thread that sends the message, so that the seller does not wait for it.

## Question 8

Stockhouse will answer outside the shop, with HTTPS and three copies of the service. Today nothing counts wrong logins. Which first protection slows down whoever guesses passwords, without giving them a way to keep ana out of work?

- **A.** Disable an account after 5 wrong passwords, until a manager opens it again.
- **B.** Count the wrong logins in the memory of each copy, and block for one minute.
- **C.** Raise the cost of the hash until each login takes about five seconds.
- **D.** Count by account and by origin in a shared place, with waits that grow and end.

## Question 9

Marina says: "If the computer breaks, we can type one hour of paper again. A whole morning would be too much." Which plan for the copies of the database meets this, with proof?

- **A.** A copy every night on another machine, and a restore that was rehearsed and timed.
- **B.** A copy every 30 minutes on the same disk, with an alert when one of them fails.
- **C.** A copy every 30 minutes on another machine, and a restore that was rehearsed and timed.
- **D.** A second PostgreSQL that repeats every change at once, in place of any copies.

## Question 10

The table `products` has three rows, with the `id` 1, 2 and 3, and its column `id` is `GENERATED ALWAYS AS IDENTITY`. `LAMP-E27` is one of them, and nobody else uses the table. Which `id` does the last statement return?

```sql
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'Again') ON CONFLICT DO NOTHING;
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'Again') ON CONFLICT DO NOTHING;
INSERT INTO products (sku, name) VALUES ('PLUG-3', 'Plug, 3 pins') RETURNING id;
```

## Question 11

You review this change in the function `once`, whose `work` does the whole operation. Its author says: "now a refused request also keeps its answer, so a repetition is cheaper". `work` raises `Refusal`, and the transaction is around `once`. What is the most serious effect?

```diff
-    answer = work()
+    try:
+        answer = work()
+    except rules.Refusal as refusal:
+        answer = {"refused": refusal.detail}
```

- **A.** Two requests with the same key both do the work, because the first one no longer waits.
- **B.** A refused transfer may keep the half that was written, because no exception undoes it.
- **C.** The table of keys grows faster, because the refused requests now leave a row there too.
- **D.** The rows stay locked for ever, because the transaction never learns that the work failed.

## Question 12

Version 1.1 was delivered this morning, with one new operation. Three copies run behind one address. Since then, about one in three requests to the new operation answers 404, and the others work. The code has no defect that you can reproduce. Which evidence do you look for first?

- **A.** The version that each copy says in `GET /health`, asked one by one.
- **B.** The plan of the queries of the new operation, with `EXPLAIN`.
- **C.** The number of the last migration, in the table `alembic_version`.
- **D.** The answer of `GET /ready` at the shared address, repeated many times.

---

[Guide](../../README.md) · [Answers](../../quizzes/senior/answers/README.md)
