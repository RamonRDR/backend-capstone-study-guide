# 0009. Strict rules unless someone asks for practice

**Status:** accepted, 2026-12-28

## Context

The same image runs on the machine of a developer and in the shop. Practice uses a public password and sample people. In the shop, either of them would open the stock to anyone who read this repository.

## Options

1. Two images, one for each place. What was tested is then not what runs.
2. A setting that turns protection on in the shop. Whoever forgets it has no protection, and nothing warns.
3. A setting that turns protection off for practice. Whoever forgets it has a service that does not start.

## Decision

Option 3. Without `STOCKHOUSE_ENVIRONMENT=practice`, the service refuses the public password, and `python -m app.seed` refuses to run. The error names the setting and never shows the address.

## Consequences

Everyone who practices needs one more variable, and the message says which one. The check knows only this one bad password. It does not say that another one is good.
