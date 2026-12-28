# Scope and Non-goals

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Decide what the first version leaves out and record the reason

## Prerequisites

[Acceptance Criteria](../acceptance-criteria/README.md).

## Concepts

The list of requirements says what version 1.0 does. It does not say what happened to the app with charts, and Marina will ask on March 1. If nobody wrote it, she will remember that she asked, and you will remember that it was "nice to have". Both are right.

The **scope** is what enters a version. A **non-goal** is something reasonable that you decided to leave out. Write three things about it:

- **What** stays out, with the client's words.
- **Why**, with a fact or an answer, not with "no time".
- **When to look at it again**, with a sign that someone can notice. "Later" is not a sign.

To decide, ask two questions. Which requirement fails without it? What does the shop do on March 1 if it is not there? If no requirement fails and the shop has an acceptable way, it can wait. The cost is real: someone will do by hand what the service does not do, and saying no takes a conversation.

## Examples

Sentence 7 says "it would be nice to have an app with charts". Marina's answer was that she wants to decide what to buy, and that a list would do. No requirement fails, because R2 already gives the quantities. So the line is:

| What | Why | When to look at it again |
|---|---|---|
| App and charts | The decision behind them is what to buy, and a list answers it | After the first month of use |

And this is how you tell her: "Version 1.0 has no app and no charts. You will have a list with the quantity of each product in each warehouse, to decide what to buy. After one month of use, we look at the list together and see what is missing."

## Expected results

Marina may accept, or she may say that the list is not enough. Both are good results in the first week, and only the first one is good in the last week. Notice that the message begins with what is out and does not hide it at the end, and that it offers what the client needs, not an apology.

## Common errors

Listing absurd things, such as "no artificial intelligence": a non-goal is something that somebody could expect. Building a part "to make it easy later": half an app is work today and a guess about tomorrow. Leaving out something that a requirement needs: without the history, R7 fails, so it is not a choice of scope.

## Safety

Protection is not an extra to cut in silence. If a version goes out without login, the plan must say who can reach the service, and the client must know. In this project, login enters before 1.0 because R6 needs it.

## Guided activity

1. In `docs/requirements.md`, create the section "Left out of version 1.0" with the line of the charts. Add a line for each of these, with reasons taken from the message and from Marina's answers: boxes "on the way"; automatic release of products set aside; prices, customers and invoices; "never fails".
2. Someone on the team proposes three additions: a third warehouse, an email when a product is running out and a photo of each product. For each one, decide: it already fits, it stays out, or it needs a question to Marina.
3. Write to Marina, in at most four sentences, that products set aside will not be released automatically.

Compare with the [answer](../answers/README.md#scope-and-non-goals).

## Summary

What stays out is a decision like any other: what, why and which sign makes you look at it again. Tell the client early, when the answer can still change the plan.

## Navigation

[Guide](../../../README.md) · [Previous: Acceptance Criteria](../acceptance-criteria/README.md) · [Next: Risks and Unknowns](../risks-and-unknowns/README.md)
