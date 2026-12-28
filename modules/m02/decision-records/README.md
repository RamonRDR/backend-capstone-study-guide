# Decision Records

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Record a decision with its context, options and consequences on one page

## Prerequisites

[Choosing Between Options](../choosing-between-options/README.md), with the comparison of the balance at hand, and the `DECISIONS.md` that you wrote in M00.

## Concepts

The code shows what you did. It never shows what you refused, nor why. In six months, someone will ask "why is the balance stored twice?" and may remove one of them to clean up. A decision record answers before the question.

It is one page, in `docs/decisions/`, with a number that is never used again and five parts:

- **Status:** proposed, accepted or replaced, with the date.
- **Context:** what was true on that day and forced a choice.
- **Options:** the real ones, each with its good and its bad side.
- **Decision:** the chosen one, in one or two sentences.
- **Consequences:** what gets easier, what gets harder and when to look again.

An accepted page is not rewritten when you change your mind. You write a new page, with the next number, that says which one it replaces. In the old page only the status changes. This way the history of the reasons stays, like the history of a balance.

Not every choice deserves a page. Use one when the choice is expensive to undo or when a reader would ask "why?". For the small ones, the three lines of M00 are enough.

## Examples

Create the folder and move your short note into it. These commands work in Bash and in PowerShell:

```bash
mkdir docs/decisions
git mv DECISIONS.md docs/decisions/README.md
```

The `README.md` becomes the index. Write the list of pages at the top, and keep the note below it. If you wish, make each file name a link:

```markdown
# Decisions

One page each, never deleted. When a decision changes, the new page says which one it replaces.

- 0001-one-direction-between-layers.md: Dependencies go in one direction

# Small choices

## Spaces around the database address are ignored

- Other option: refuse the address with an error.
- Reason: a space at the end is invisible, and it is never part of a valid address.
```

Now the first page, `0001-one-direction-between-layers.md`, about the rule that you already test. Fill this form in the language of your team:

```markdown
# 0001. Dependencies go in one direction

**Status:** accepted, 2026-12-28

## Context

## Options

## Decision

## Consequences
```

## Expected results

This is what the finished page of the guide says:

| Part | Content |
|---|---|
| Context | The files are small and will grow. If all may import all, a change of the database reaches the routes |
| Options | One file for everything: fast today, hard to test later. Folders for each feature: good for many people, too much for one. Files by responsibility, with a rule |
| Decision | The third one, with the rule of each file |
| Consequences | A test fails when an import breaks the rule. A simple feature touches two or three files. If a file passes about 300 lines, look at the second option again |

The last sentence is the most useful one for the future: it says what would make this decision wrong.

## Common errors

Writing the page weeks later: you remember the winner and forget the reasons. Listing only advantages: a decision without a price was not a decision. Writing ten pages in one day, about names of variables: nobody will read the important one.

## Safety

The pages go into the repository, and maybe the repository becomes public. Write the reason, but not the passwords, internal addresses or known weaknesses that are still open. Write about the choice and not about the person who disagreed.

## Guided activity

1. Write `0002-balance-beside-its-history.md` from the comparison of the last lesson, and add it to the index. Do not open the page of the guide before you finish.
2. Imagine that a year has passed. Three people work on Stockhouse, `main.py` has 700 lines, and you decide to use one folder for each feature. The last page is 0008. Which files do you create or change, and what changes in each one? Only describe it, without doing it.

Commit the pages and compare with the [answer](../answers/README.md#decision-records).

## Summary

One page for each expensive choice: context, options, decision and price. An old page is replaced, never rewritten.

## Navigation

[Guide](../../../README.md) · [Previous: Choosing Between Options](../choosing-between-options/README.md) · [Next: Resources and Operations](../resources-and-operations/README.md)
