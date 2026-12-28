# Documentation for the Next Person

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Write a README and an operation page that let someone else run the service

## Prerequisites

[From an Issue to a Fix](../from-issue-to-fix/README.md), with everything committed and the README that you repaired in M07. Add the line `*.dump` to `.gitignore`: it keeps out of Git the copies of the database of this lesson.

## Concepts

In M07 your README passed on a clean machine, with you in front of it. The next person has less than that: a problem, little time, and nobody to ask. Two pages serve two moments:

| Page | Who reads it | Order |
|---|---|---|
| `README.md` | Someone who arrives and wants to see it working | What it is, start, if it does not start, change, where to look |
| `docs/operation.md` | Someone who takes care of it, often with a failure in front of them | By symptom, not by component |

"By symptom" means that the reader looks for what they see, "503, database unavailable", because they do not know yet that the subject is called "connection settings".

A page has a cost: it becomes old in silence. So write only commands that you ran, and link the rest instead of repeating it.

## Examples

The section that nobody tests is the copy of the data. Build it by doing it. With Docker, copy the database and restore it in **another** one, called `rehearsal`:

```bash
docker compose exec database pg_dump --username stockhouse --format custom --file /tmp/stockhouse.dump stockhouse
docker compose cp database:/tmp/stockhouse.dump stockhouse.dump
docker compose cp stockhouse.dump database:/tmp/restore.dump
docker compose exec database createdb --username stockhouse rehearsal
docker compose exec database pg_restore --username stockhouse --dbname rehearsal --exit-on-error /tmp/restore.dump
```

Without Docker, create the other database as the administrator, with `CREATE DATABASE rehearsal OWNER stockhouse;`. Then use the programs that came with your PostgreSQL:

```bash
pg_dump --dbname postgresql://stockhouse:practice-only@127.0.0.1:5432/stockhouse --format custom --file stockhouse.dump
pg_restore --dbname postgresql://stockhouse:practice-only@127.0.0.1:5432/rehearsal --exit-on-error stockhouse.dump
```

In a third terminal, change the end of `STOCKHOUSE_DATABASE_URL` from `/stockhouse` to `/rehearsal`, and ask the copy:

```bash
python tools/sql.py "SELECT count(*) FROM movements"
python tools/sql.py queries/disagreements.sql
python tools/sql.py queries/what-happened.sql
```

## Expected results

On Linux with PostgreSQL 17 in Docker, with only the sample data in the original. Yours has more lines:

```text
count
7
(1 rows)
product_id  warehouse_id  balance  history
(0 rows)
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
(3 rows)
```

Compare the count with the same query in the original. Now you have a sentence for the page that few services can write: "this copy was restored on this day, with this number of movements". `pg_dump` makes a [consistent copy](https://www.postgresql.org/docs/17/app-pgdump.html) while the service works, so nobody has to stop selling.

## Common errors

"aborting because of server version mismatch": your `pg_dump` is older than the server. Use the one of PostgreSQL 17. "database rehearsal already exists": the last rehearsal was not removed. Writing "configure the database properly": the reader does not know what "properly" is, so write the command and what must appear. Explaining the history of the project before the first command.

## Safety

The copy has the names of the people and the hashes of their passwords, so protect it like the database and keep it out of Git. Restore only into a database created for that, never over the one in use, and read the name twice before `dropdb`. With a real password, do not write it in the command, because the terminal keeps it.

## Guided activity

1. A colleague made the copy with one more option, `--schema-only`. The file has 15 KB, and `pg_restore` ends without an error. Predict what each of the three questions above answers in that copy. Which one is dangerous? Check it in a database called `rehearsal2`, and remove both databases at the end, with `docker compose exec database dropdb --username stockhouse rehearsal2`, or with `DROP DATABASE rehearsal2;` without Docker.
2. Write `docs/operation.md` with these parts: is it working, how to read the log, what to do by symptom, copy and restore, add a person, a person leaves, go back a version. For the symptoms, use your notes of [Diagnosing a Failure](../diagnosing-a-failure/README.md). Then check that your README answers its five questions, and that each link opens.
3. Test both with someone who does not know the project. Give three tasks: start the service and find the quantity of lamps, with a clock (Q3 allows 15 minutes); find why it stopped, after you start it with port 1 in the address; make a copy and prove that it can be restored. Do not speak. Write down each place where the person stops, and repair the page, not the person. Alone, do it tomorrow, in a new folder and a new terminal, copying only what the pages say.

Compare with the [answer](../answers/README.md#documentation-for-the-next-person).

## Summary

The README is for who arrives, and the operation page is for who has a problem. Write only commands that you ran, restore a copy before you trust it, and let another person find what is missing.

## Navigation

[Guide](../../../README.md) · [Previous: From an Issue to a Fix](../from-issue-to-fix/README.md) · [Next: The Demonstration](../the-demonstration/README.md)
