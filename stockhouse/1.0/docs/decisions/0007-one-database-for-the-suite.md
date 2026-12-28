# 0007. One database for the suite, cleaned before each test

**Status:** accepted, 2026-12-28

## Context

Until 0.4, each test created a schema, ran every migration and deleted it. The suite took about 24 seconds on one machine, and every new migration made every test slower.

## Options

1. Keep one schema for each test. Nothing can leak from one test to another, and it is slow.
2. Undo each test with a transaction that never commits. It is the fastest, but the service opens its own transactions, and simultaneous requests need data that was really committed.
3. Replace PostgreSQL with something lighter. The locks, the rules of the tables and the queries would not be the real ones.
4. Migrate once, and empty the tables before each test with `TRUNCATE ... RESTART IDENTITY`.

## Decision

Option 4. The tests of the migrations are the exception: they need a schema without tables, and each one creates its own.

## Consequences

The same machine now needs about 12 seconds, with more tests. A new table must be in the models, or nobody cleans it. Two runs of the suite in the same database would clean each other's data, so each one needs its own schema, in `STOCKHOUSE_TEST_SCHEMA`.
