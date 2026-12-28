# The Client and the Request

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Read the request of a fictional company and separate facts, wishes and doubts

## Prerequisites

[Readiness Check](../readiness-check/README.md).

## Concepts

Clients rarely send a list of requirements. They tell a story, with problems, ideas and hurry in the same message. If you start coding from the story, you will build your interpretation of it. So first sort what you received into three groups:

- **Fact:** something that happens or happened, and that someone could show you.
- **Wish:** what the client wants to be different. It may be essential or only nice to have.
- **Doubt:** what you still cannot build, because the message allows two different readings.

One sentence may go to more than one group. Do not solve the doubts now, and do not hide them. A doubt written down costs one question. A doubt that you answered alone, in silence, costs a rewrite.

## Examples

The client of this guide is Lumen Supplies, a fictional company that sells electrical products. The manager, Marina, sent this message:

1. "We sell lamps, cables and switches, and we keep them in two warehouses, North and South."
2. "Today each warehouse has its own spreadsheet."
3. "Last month we sold 12 lamps that we did not have. Two sellers looked at the same number at the same time."
4. "Sometimes boxes go from one warehouse to the other, and for a few hours nobody knows where they are."
5. "When a customer needs time to decide, we set the products aside."
6. "Only some people should be able to correct the numbers, and I want to know who did it."
7. "It would be nice to have an app with charts."
8. "I need a modern system that never fails, as soon as possible."

## Expected results

These are the first three sentences, sorted:

| Sentence | Fact | Wish | Doubt |
|---|---|---|---|
| 1 | Three kinds of product, two warehouses | None | Can a third warehouse open? |
| 2 | Two separate spreadsheets | One place for both, but she did not say so | Do the spreadsheets stop, or continue beside the system? |
| 3 | 12 lamps sold without stock, with the cause | Never sell what does not exist | What should the second seller see? |

Sentence 3 is the most valuable one: it has a number, a cause and a loss. The word "modern" of sentence 8 has none of them.

## Common errors

Turning a wish into a fact: "they need an app" is your conclusion, not what happens today. Throwing away a vague sentence: "never fails" hides a real worry, and one question can find it. Writing technical doubts for the client: Marina can say how long products stay aside, but not which index to create.

## Safety

Real requests bring real names, prices and complaints. Keep them out of a public repository. Here the company, Marina and the numbers are invented, so you can publish your notes.

## Guided activity

Copy the message to a file called `request.md`. Below it, make the same table for sentences 4 to 8. Write each doubt as a question that Marina can answer without knowing programming. Mark the two doubts that would change the project most.

Compare with the [answer](../answers/README.md#the-client-and-the-request). Your doubts may be different and also good.

## Summary

Before you plan, sort the message into facts, wishes and doubts. Keep the client's words, and write each doubt as a question. The next module turns them into requirements.

## Navigation

[Guide](../../../README.md) · [Previous: Readiness Check](../readiness-check/README.md) · [Next: The Stockhouse Project](../the-stockhouse-project/README.md)
