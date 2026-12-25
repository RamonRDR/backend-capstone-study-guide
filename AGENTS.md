# Agent instructions

[English](AGENTS.md) · [Português](docs/localized/AGENTS.pt-BR.md) · [Español](docs/localized/AGENTS.es.md)

Each PR follows the same gates: approved scope, verified baseline, focused branch, implementation with tests, Actions logs read on the exact HEAD, Codex Review on the exact HEAD, findings fixed and revalidated, a separate final audit, explicit squash authorization and a check of `main` after the merge. No direct push to `main`, auto-merge, bypass, force push or unresolved review thread. A green check is not permission, and checks are never disabled to merge. Commits use Conventional Commits in English and the maintainer's noreply address.

A PR may bring together the modules of one sprint, with at least one commit per module. Contributors may write in parallel, each in a separate folder; one integrator changes the shared files, reviews the whole and answers for the PR.

- Validators and their tests use only the Python standard library.
- Actions are pinned by full commit SHA, with read-only permission by default.
- Keep the three languages equal in objectives, sequence, code and results.
- Every activity is published with its answer or commented solution, in the three languages.
- Use fictional data. No real credentials, personal data, paid services or private links.
- Learner code never runs in CI.
- Report anything that was not verified.
- The four check names in `.github/workflows/quality.yml` are required by the ruleset. Do not rename them.
