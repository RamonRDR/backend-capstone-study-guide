# The Stockhouse Project

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Find your way around the Stockhouse milestones and compare one with the next

## Prerequisites

[The Client and the Request](../the-client-and-the-request/README.md) and [Git](https://git-scm.com/downloads).

## Concepts

Stockhouse is the service that answers Marina's request: an API that knows what is in each warehouse. In this guide it grows in seven milestones. A milestone is a version that works from start to end, even when it does little.

| Milestone | Ready after | What it can do |
|---|---|---|
| 0.1 | M02 | Say whether it is alive and ready to work |
| 0.2 | M03 | Create its tables with a migration and load sample data |
| 0.3 | M04 | Record entries, withdrawals, transfers and reservations |
| 0.4 | M05 | Ask who you are, and record who did what |
| 0.5 | M06 | Prove its rules with a complete test suite |
| 0.6 | M07 | Start with one command and pass through a pipeline |
| 1.0 | M08 | Be documented, demonstrated and delivered |

Each milestone is a complete folder, not a list of changes. If you get stuck, you can compare your version with the finished one, or copy it and go on from there. The folder shows one good solution, not the only one.

## Examples

Get the guide, and copy the first milestone to a folder of your own beside it:

```bash
git clone https://github.com/RamonRDR/backend-capstone-study-guide.git
cp -r backend-capstone-study-guide/stockhouse/0.1 my-stockhouse
```

In PowerShell, the copy is:

```powershell
Copy-Item -Recurse backend-capstone-study-guide/stockhouse/0.1 my-stockhouse
```

Open `my-stockhouse/app/__init__.py`, change the version to `0.1.1` and save. Then ask Git for the difference between the two folders. They do not need to be a repository:

```bash
git diff --no-index backend-capstone-study-guide/stockhouse/0.1 my-stockhouse
```

## Expected results

The lines that start with a minus sign are in the milestone, and the ones with a plus sign are in your copy:

```diff
 """Stockhouse: stock of a fictional company with more than one warehouse."""
-__version__ = "0.1.0"
+__version__ = "0.1.1"
```

The same command compares two milestones, for example 0.1 with 0.2, when you reach M03. Add `--stat` to see only the names of the files that changed. Start there: the list of files says where to look.

## Common errors

Editing the files inside `stockhouse/0.1`: you lose the version to compare with. Work only in `my-stockhouse`. Copying the next milestone before trying: you will have the code, but not the decision. Comparing after running the service: Python creates `__pycache__` folders, which also appear in the difference and can be ignored.

## Safety

The guide also contains folders with planted defects, such as `practice/defects`. They are wrong on purpose, and each one says so. Do not copy code from there.

## Guided activity

Put the version back to `0.1.0`. Then read the four files of `my-stockhouse/app`, which have fewer than 90 lines together, and answer:

1. Which file is the only one that knows how to reach PostgreSQL?
2. Where does the address of the database come from, and what happens when it is missing?
3. Which sentences of Marina's message does milestone 0.1 already solve?

Compare with the [answer](../answers/README.md#the-stockhouse-project).

## Summary

Stockhouse grows in seven complete versions. Work in your own copy, keep the milestones untouched, and use `git diff --no-index` to see what separates one from the other.

## Navigation

[Guide](../../../README.md) · [Previous: The Client and the Request](../the-client-and-the-request/README.md) · [Next: Preparing the Environment](../preparing-the-environment/README.md)
