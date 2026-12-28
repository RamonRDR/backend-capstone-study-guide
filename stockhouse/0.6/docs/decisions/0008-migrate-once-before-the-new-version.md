# 0008. Migrate once, before the new version starts

**Status:** accepted, 2026-12-28

## Context

A new version may need new tables. Someone must create them, once, and the service must not work before that. One day two copies of the service may start together.

## Options

1. A person runs the command by hand. It is simple, and one day it is forgotten.
2. The service migrates when it starts. Nothing is forgotten, but every copy tries at the same time, the service needs permission to change tables during its whole life, and a slow migration looks like a service that does not start.
3. A separate step of the delivery, which runs once, ends, and lets the service start only when it succeeds.

## Decision

Option 3. In Compose, it is the service `migrate`, with the same image and another command. The migration also takes a lock of PostgreSQL, in `migrations/env.py`, so two steps that start together run one after the other.

## Consequences

When a migration fails, the new version does not start, and the log of `migrate` says why. A plain `docker compose up` has already replaced the old version by then. [delivery.md](../delivery.md) shows how to run `migrate` first and keep the old one working. For that, the new tables must also serve the old code: first add, and remove only in a later version. The lock protects only who uses this file. SQL typed by hand does not ask for it.
