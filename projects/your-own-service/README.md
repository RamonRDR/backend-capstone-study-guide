# Your Own Service

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Take a service of your choice from the request to a demonstration reviewed with a rubric.

**Level:** Senior · **Time:** 20-40 hours · **Before:** [Closing Version 1.0.0](../../modules/m08/closing-version-one/README.md)

## Context

Stockhouse had a client, a plan and a guide beside you. This time nobody tells you what to build. You choose a small service, for a person who exists or could exist, and take it from the first request to a demonstration that another person reviews.

This is the project to show in an interview. What makes it good is not its size. It is that each part can be explained: why it exists, how you know that it works, and what you left out.

## Requirements

Choose the subject first. A good one passes these four questions:

- **Is there a rule that two people at once can break?** Without one, the service is only a form over a table.
- **Can you say it in one sentence to someone who does not program?** If you need three, it is too large.
- **Does it fit in three or four tables?** Leave the rest for a second version.
- **Can it live only with invented data?** Avoid health, money of real people and children.

It cannot be a stock, and it cannot be the service of the solution. Some ideas: the queue of a repair shop, the tools that neighbours lend to each other, the seats of a small theatre, the shifts of a group of volunteers. Then deliver:

1. The eight documents of the folder, in the language that you prefer. Each `TODO` says what goes in its place.
2. The service, in a repository of its own, with the tables created by migrations and the main rule guarded by the database.
3. Tests with a real database, one of them with two requests at once in an order that the test decides.
4. Login, and at least one operation that not everybody may use.
5. A `README.md` with which another person starts it without asking you anything.
6. A copy of the data that was restored, and not only made.
7. A demonstration of ten minutes to a person, and a review with the rubric below.

## Start

In a terminal with the environment of your Stockhouse, from the folder of the guide:

```bash
python practice/exercise.py start m09/your-own-service ../your-own-service
cd ../your-own-service
git init
git add -A
git commit -m "docs: start the project"
```

The folder has only documents, numbered in the order of the work. Begin with [the request](../../practice/m09/your-own-service/start/1-request.md) and stop there until you have answers from a person. If you invent the client, ask a friend to play the part and to change their mind once.

Put the code in the same folder, and commit each slice when it works. Write each document at its moment: a design written after the code only describes the code. When you want to see what is still open, go back to the folder of the guide:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/your-own-service ../your-own-service
```

## What the checker sees

Very little: that the eight documents exist and that no `TODO` is left in them. It does not open your code, does not run your tests, and cannot tell a good decision from a bad one. Zero problems means that the documents are complete, and nothing more.

The rest belongs to people. Give the rubric to someone who did not see you work, let them start the service alone, and stay silent for the first ten minutes. Read the [solution](solution/README.md) after your own requirements are written, so that it does not choose for you.

## Rubric

| Point | 0: missing | 1: with holes | 2: solid |
|---|---|---|---|
| Request | It begins with the technology | The wishes were copied as requirements | The problem is clear, and some wishes were left out with a reason |
| The rule | Only in a sentence | In the code, and two people at once break it | In the database, with a test of two at once |
| Proof | "It works for me" | Tests that nobody saw failing | Each important test was seen failing, and the real output is in the document |
| Delivery | It runs only where it was written | It starts elsewhere, and nobody restored a copy | Another person started it alone, and a copy was restored |
| Honesty | No limits are written | A list of limits, without reasons | What is missing, why, and what would change your decisions |

## Extensions

1. The person who asked for it now wants something that breaks one of your decisions. Which document changes first?
2. Present the service in two minutes, without a screen, to someone who programs. What do you say, and what do you wait to be asked?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Inherited Service Rescue](../inherited-service-rescue/README.md)
