# Issues and Milestones

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Write issues that can be started without a conversation and group them in milestones

## Prerequisites

[Vertical Slices](../vertical-slices/README.md). GitHub is optional here. To learn its screens, see [issues, labels, milestones and projects](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/github/03-issues-and-planning/README.md).

## Concepts

A slice is still too large to start on a Tuesday evening. An **issue** is one piece of it, written so that someone can begin. The test is simple: could a person who was not in the conversation start today, and know when to stop? That person may be you, in three weeks.

Four parts are enough:

- **Title:** the result, not the activity. "Refuse a withdrawal beyond the available units", not "work on withdrawals".
- **Why:** the requirement and one sentence of context.
- **Ready when:** a few checks with yes or no, taken from the acceptance examples.
- **Not here:** what a careful person might add, and should not.

Do not write the code in the issue. If you already know how to do it, one hint is enough. And write only the issues of the next milestone: the ones for 0.6 will change before you get there. For now, the slice in the plan is enough for them.

A **milestone** groups the issues that make one version. It ends when the version can be shown, not when most of the issues are closed: nine of ten closed may still mean that nothing works.

## Examples

Someone wrote this issue in a hurry:

```markdown
# Withdrawals

Do the withdrawals like Marina said. Take care with the stock problem!
```

The same work, for the milestone 0.3, in a version that can be started:

```markdown
# Refuse a withdrawal beyond the available units

Milestone: 0.3. Requirement: R3.

## Why
Last month the shop sold 12 lamps that it did not have.

## Ready when
- [ ] With 25 lamps in North, a withdrawal of 25 is accepted and leaves 0.
- [ ] With 25 lamps in North, a withdrawal of 26 is refused.
- [ ] The refusal says how many units are available.
- [ ] After a refusal, the balance and the history are the same as before.

## Not here
Simultaneous withdrawals (Q1) have their own issue. 0.3 is not delivered without it.
```

## Expected results

Read the two as a new person on the team. The first one needs at least three questions: what did Marina say, which problem and when is it ready? The second one answers them. It also protects from a surprise: it says that Q1 is missing, where it went and that 0.3 cannot go out without it.

Writing it takes some minutes. That is the cost, and it is worth paying when the work takes hours. For a spelling mistake, the title is enough.

## Common errors

"Improve", "work on" and "take care" in a title: no one knows when it ends. An issue that takes more than two or three days: split it by result, not by file. Copying the whole requirement: write its ID, so that there is one place to change. Closing an issue because the code is written: close it when each check has been seen.

## Safety

In a public repository, anyone can read the issues. Do not paste an address with a password, a real customer or a log that you did not read. If you find a security problem in a real project, do not open a public issue. Look for its security policy first.

## Guided activity

1. List what you would have to ask before you start this issue:

```markdown
# Improve the sample data

Add more products and make it work when we run it again.
```

2. Write three issues for the milestone 0.2, which is slice 2 of the plan: the tables, the sample data and the answers to Marina's questions. Use the four parts. Save them in `docs/issues`, one Markdown file for each, or open them on GitHub in a milestone called 0.2.
3. Read each one as a person who never talked to Marina. Mark the first word that you would need to ask about, and repair it.

Compare with the [answer](../answers/README.md#issues-and-milestones).

## Summary

An issue is ready to start when a stranger knows why it exists, when it ends and what does not belong to it. Group issues by a version that can be shown, and write only the next ones.

## Navigation

[Guide](../../../README.md) · [Previous: Vertical Slices](../vertical-slices/README.md) · [Next: Estimating and Replanning](../estimating-and-replanning/README.md)
