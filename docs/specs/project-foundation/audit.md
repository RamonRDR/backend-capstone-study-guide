# Audit

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Checked locally on 2026-12-28 on Linux:

- The foundation validator, the curriculum validator and the unit tests pass, with the standard library only.
- Stockhouse 0.1 passes its tests with PostgreSQL 17 in Docker and with PostgreSQL 16 installed directly. In both it starts, reports its version, stays alive when the database stops and is ready again when the database returns.
- Every link of the overlap map leads to a file that exists in the published release, in the three languages.

Repository read back on 2026-12-28: public, MIT, `main` at `2c64c2e`. The ruleset `main protection` (30489965) is active and requires the four checks in strict mode.

Not verified by this record: the GitHub runners and Codex Review. Their evidence belongs to the PR.
