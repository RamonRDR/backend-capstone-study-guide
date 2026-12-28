# Audit

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Checked locally on 2026-12-28 on Linux:

- The foundation validator, the curriculum validator and the unit tests pass, with the standard library only.
- Stockhouse 0.1 passes its tests with PostgreSQL 17 in Docker and with PostgreSQL 16 installed directly. In both it starts, reports its version, stays alive when the database stops and is ready again when the database returns.
- Every link of the overlap map leads to a file that exists in the published release, in the three languages.

Repository read back on 2026-12-28: public, MIT, `main` at `2c64c2e`. The ruleset `main protection` (30489965) is active and requires the four checks in strict mode.

Not verified by this record: the GitHub runners and Codex Review. Their evidence belongs to the PR.

## Sprint 2

Sprint 1 closed on 2026-12-28: PR 2 squashed as `9b39642`, with the four required checks green on `main`.

Checked locally on 2026-12-28 on Linux, with Python 3.13 and PostgreSQL 17 in Docker:

- The commands of M00 were run in a separate folder, as a learner does, and the outputs shown come from them.
- The checker accepts Stockhouse 0.1 with the database running and stopped, and rejects the eight planted defects, each with the exact problems expected. Four of them pass while the database is running, and the lesson about `/ready` shows why both states matter.
- The links to other guides lead to published releases, in the three languages.

Not verified: the installation of Python, Docker and PostgreSQL, which was read in the official documentation. The PowerShell commands that copy files and handle the variable were run with PowerShell 7 on Linux, not on Windows; the activation script and `curl.exe` were not run.
