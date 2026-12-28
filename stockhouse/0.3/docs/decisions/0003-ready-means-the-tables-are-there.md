# 0003. Ready means that the tables are there

**Status:** accepted, 2026-12-28

## Context

In 0.1, `/ready` asked only whether PostgreSQL answered. Now a database without tables also answers, and every operation would fail.

## Options

1. Compare the number of the last migration with the one that the code expects.
2. Create the tables when the service starts.
3. Ask for the tables and columns that this version uses, without reading any row.

## Decision

Option 3. Option 1 would make the old version stop being ready as soon as the database moves forward, even when nothing that it uses changed. Option 2 hides a migration inside a start, and two copies of the service would try it together.

## Consequences

Migrations are a separate step, before the new version starts. A type that changed in place is not noticed, so migrations also need tests.
