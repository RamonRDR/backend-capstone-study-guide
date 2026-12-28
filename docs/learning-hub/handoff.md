# Handoff to Learning Hub

[English](handoff.md) · [Português](handoff.pt-BR.md) · [Español](handoff.es.md)

This page tells a site how to use the content of this guide safely. **State: no integration is active.** No site uses this content yet.

## What the site receives

- The [contract](../../integration/contract.json) names the guide, the languages, the data files and the frozen paths.
- The [manifest](../../curriculum/manifest.json) lists the 12 modules and 96 entries in order, with IDs that never change. Its [schema](../../schemas/curriculum-manifest.schema.json) says which fields exist.
- The JSON files in [assessments](../../assessments/quizzes.json) hold the quizzes, challenges, questions and mock interviews. The answers come in the same files, so the site must hide them until the learner asks.
- The lessons, projects and reference are Markdown pages in three languages.

Files outside the frozen paths, such as this page and the main README, are not part of the snapshot. A link to one of them must open on GitHub.

## Rules for the consumer

1. Use one full commit SHA. A branch, a tag or a short SHA is refused.
2. Keep the lock in the consumer, outside this repository. It records the commit, the tree, and the Git ID, the SHA-256 and the size of each file.
3. Read the files from Git, and refuse links, submodules, unsafe paths, and missing, extra or changed files.
4. Validate the data with your own copies of the contract, the schema and the validators, never with those of the snapshot.
5. Never execute code from the snapshot. `local_only` means that the learner runs the code on their own computer. The site only shows it.
6. Treat Markdown as untrusted text: do not accept raw HTML or scripts from it.
7. Activate a snapshot only after every check passes, and keep the previous one.

A lock proves that the content is the one that was approved. It does not prove that the content is good, so a person reviews it before approving the lock.

## The reference consumer

The [script](../../scripts/consumer.py) follows these rules with Python 3.12 and Git only. Run it from a trusted copy of this repository. `GUIDE` is a clone with the commit, and `STORE` is a folder of the consumer:

```text
python -m scripts.consumer lock GUIDE COMMIT > lock.json
python -m scripts.consumer check GUIDE lock.json
python -m scripts.consumer activate GUIDE lock.json STORE
python -m scripts.consumer rollback STORE
```

- `lock` describes a commit. It does not approve it.
- `check` compares the commit with the lock and validates the content.
- `activate` checks, stores the snapshot and then makes it the active one. If a check fails, the active snapshot stays the same.
- `rollback` checks the previous snapshot again and makes it active.

The [tests](../../tests/test_consumer.py) show what is refused. A site can use another language, if it refuses the same cases.

## Before an integration

- [ ] Version 1.0.0 is published, and its commit is the one in the lock
- [ ] A person reviewed the content and approved the lock
- [ ] The site refuses the cases of the tests
- [ ] The three languages, the order, the links and the hidden answers were checked in the site
- [ ] The return to the previous snapshot was tested in the site

Each update of the content repeats this list with a new commit and a new lock. A change in the structure of the data needs a new `schemaVersion` and a reviewed [ADR](../adr/0007-integration-contract.md).
