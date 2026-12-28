# What a Capstone Is

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Explain what an integrating project adds to separate exercises and what it does not prove

## Prerequisites

Reading simple Python and knowing what an API and a database are. Nothing needs to be installed for this lesson.

## Concepts

In an exercise, someone already decided what to build, where the code goes and how you know that it is right. A capstone is a final project that gives these decisions to you. You start from the request of a client and end with a service that other people can start, use and question.

| Separate exercises train | A capstone adds |
|---|---|
| One technique, with a clear statement | Choosing the technique from an unclear request |
| Code that starts from zero each time | Code that you must change next month |
| An answer to compare with | A decision to explain, with what you gave up |

It does not prove everything. One project by one person does not show how you work in a team for months, how the service behaves with thousands of real users, or that you will get a job. When you present it, say what it proves and also what it does not. That makes the rest easier to believe.

## Examples

Two people describe the same project to a reviewer. The first one says:

- "I built a professional, scalable and secure stock API with FastAPI and PostgreSQL."

The second one says:

- "The client sold products that were not in stock, because two sellers read the same number. I made a test that repeats the problem with 20 requests at the same time. It fails in my first version and passes in the current one. I tested it on one machine only."

## Expected results

The first description has adjectives and nothing to check. The second one has a problem, a decision, a proof that the reviewer can run and a limit. You will build that same proof in a later module of this guide.

## Common errors

Starting with the technology: "I want to use queues" is not a problem of a client. Adding features until the last day, so that nothing is finished: a small service that works and is explained is worth more. Copying the finished version and presenting it as yours: the first question about a decision shows it.

## Safety

A project that you show to other people must not contain real data. Use invented companies, people and numbers from the first day, because removing real data from the history of a repository later is difficult.

## Guided activity

Someone wrote these sentences about their own capstone. For each one, answer: does the project prove it, prove it in part or not prove it? Say which evidence you would ask for.

1. "I can turn an unclear request into a list of what will be built."
2. "The service supports ten thousand customers."
3. "I work well in a team."
4. "Anyone can start the service with the instructions in the repository."

Then write one sentence about what you want your own project to prove. Keep it: you will read it again at the end. Compare with the [answer](../answers/README.md#what-a-capstone-is).

## Summary

A capstone trains the decisions that exercises make for you, from the request to the delivery. It proves what someone can check, and no more. Say both parts.

## Navigation

[Guide](../../../README.md) · [Next: Readiness Check](../readiness-check/README.md)
