# Technical Interview Questions

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Answer aloud in two or three minutes, as in an interview. Then compare with the model answer and use its rubric. The model is one good answer, not the only one.

## Question 1

**Junior** · **Difficulty:** foundational

A rule of the business can live in the code or in a constraint of the database. How do you decide?

## Question 2

**Junior** · **Difficulty:** foundational

When does an API answer 401, when 403 and when 404? Give an example of each one.

## Question 3

**Junior** · **Difficulty:** foundational

A service has `/health` and `/ready`. Why are there two, and what would go wrong with only one?

## Question 4

**Junior** · **Difficulty:** foundational

The tests could use a real PostgreSQL, a lighter database in memory or a substitute written by you. What would you choose?

## Question 5

**Junior** · **Difficulty:** foundational

What does a transaction guarantee, and what does it not guarantee? Use an operation that changes two tables.

## Question 6

**Junior** · **Difficulty:** foundational

Why use migrations, if someone can run an `ALTER TABLE` by hand in the database?

## Question 7

**Junior** · **Difficulty:** foundational

How should a service keep the passwords of its users, and why is encrypting them not a good answer?

## Question 8

**Junior** · **Difficulty:** foundational

All the tests of a project pass. What does that prove, and how do you find out whether they are good tests?

## Question 9

**Mid-level** · **Difficulty:** intermediate

Compare a lock on the row with an optimistic check, such as a version number. When do you use each one?

## Question 10

**Mid-level** · **Difficulty:** intermediate

A client may send the same request twice. When is a unique constraint enough, and when do you need an idempotency key?

## Question 11

**Mid-level** · **Difficulty:** intermediate

A list grows every day. Compare pages by number, with `OFFSET`, and pages that continue from the last item. Which one do you choose?

## Question 12

**Mid-level** · **Difficulty:** intermediate

A report that took one second now takes twenty. Walk me through what you do before you create an index.

## Question 13

**Mid-level** · **Difficulty:** intermediate

How do you know whether a change in an API breaks its clients, and how do you deliver one that does?

## Question 14

**Mid-level** · **Difficulty:** intermediate

What do you write in the log of a backend service, and what do you never write there?

## Question 15

**Mid-level** · **Difficulty:** intermediate

The same image runs on your machine and in the shop. How do you handle what is different, and what happens when someone forgets a setting?

## Question 16

**Mid-level** · **Difficulty:** intermediate

What do you gain by separating routes, rules and access to the database, and when is this separation too much?

## Question 17

**Senior** · **Difficulty:** advanced

A new version has a defect in production. How do you decide between going back and going forward with a fix?

## Question 18

**Senior** · **Difficulty:** advanced

Someone proposes a queue between the API and the stock, "so that it scales". How do you evaluate it?

## Question 19

**Senior** · **Difficulty:** advanced

How do you decide what stays out of the first version of a product, and how do you defend that decision?

## Question 20

**Senior** · **Difficulty:** advanced

A small service starts to receive real users, and you may create only three alerts. Which ones do you choose?

## Question 21

**Senior** · **Difficulty:** advanced

The page of balances is slow at busy hours, and someone wants a cache in front of it. What do you ask before you say yes?

## Question 22

**Senior** · **Difficulty:** advanced

A test fails once in every twenty runs, and the team runs the pipeline again until it is green. What do you do?

## Question 23

**Senior** · **Difficulty:** advanced

A security review of a small service gives you fifteen findings, and you have one week. How do you order them?

## Question 24

**Senior** · **Difficulty:** advanced

When would you split one service into two, and what do you lose on the day you do it?

---

[Guide](../../README.md) · [Answers](../../interviews/questions/answers/README.md)
