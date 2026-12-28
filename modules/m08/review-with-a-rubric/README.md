# Review with a Rubric

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Receive a review with a rubric, answer each point and record what you will change

## Prerequisites

[The Demonstration](../the-demonstration/README.md), with your pages in `docs` committed. If possible, someone who will look at your project for about an hour.

## Concepts

Ask a friend "what do you think of my project?" and you receive "very good!". The question allows nothing else. A **rubric** is a list of points, each one with what to look at and a small scale, so the reviewer looks instead of being kind:

| Points | Meaning |
|---:|---|
| 0 | It is missing |
| 1 | It exists, with holes that matter |
| 2 | It works, and there is proof |

The other half is yours. Each point receives one of three answers: **changed**, with the commit; **will change**, with an issue; **will not change**, with the reason. "Thank you" is not an answer, and neither is explaining that the reviewer did not understand. If they did not understand, a page failed.

You are not obliged to accept everything. A refusal with a reason shows more than ten changes made to please.

## Examples

These are three lines of a review of Stockhouse 1.0, the milestone that you are reaching. The reviewer is invented. What was seen is real, and you can repeat it:

| Point | Points | What was seen |
|---|---:|---|
| The limits are written | 1 | I pretended that Marina forgot the password. No command changes one, `add marina manager` says that there is already a user, and no page admits it |
| The code can be changed | 1 | I looked for where a new reason, "return", would enter. If someone forgets `change_for`, a return takes units out in place of putting them back |
| The access is closed | 1 | I sent many wrong logins, and nothing stopped me |

## Expected results

The author answers:

| Point | Answer |
|---|---|
| Forgotten password | **Will change**, issue "Change the password of a person with a command". Until then, it enters the list of what is missing |
| A new reason | **Will not change** now. The API and the table refuse an unknown reason, so nobody can record a return today. Whoever adds it starts with a test of `change_for` |
| Guesses without a limit | **Will change** before the service leaves this machine. It is already the first open item in `docs/security.md` |

The first line is the most valuable: the author had read the project a hundred times and never forgot a password. The third one found nothing new, and that is good news about the page. Nobody added the points up. A total hides which one is 0.

## Common errors

Answering at once: read everything, wait some hours and then write. Changing everything that was asked, also what makes the project worse. Asking for a review of "everything": give the rubric and one hour. Filling the rubric yourself and calling it a review: it is useful, and it is weaker evidence, so say who filled it.

## Safety

Give the reviewer the repository and the practice data, never access to a service in use or to your secrets. The reviewer tries wrong logins only on their own copy. If the review finds a weakness in a service that people already use, it does not go to a public page before the repair.

## Guided activity

1. Before your own review, train the answer. These four comments arrived about Stockhouse. For each one, check whether it is true, choose one of the three answers and write it:

- "You should keep the tokens in Redis. Everybody does."
- "I found no test of two sales at the same time, and that was the whole point."
- "I refused a sale on purpose and looked in the log. It does not say which product it was."
- "The port 5433 was in use on my machine, and I lost ten minutes."

2. Create `docs/review.md` with a table: point, what to look at, points, what was seen, your answer. Use these eight points and write what to look at in each: the request is met; the stock is right; the code can be changed; the tests notice; the access is closed; it starts from zero; it can be operated; the limits are written.
3. Give it to the reviewer, receive it without defending yourself, and answer every line. Alone, wait a day and fill it as if the project belonged to someone else. Do the changes that are small, open an issue for each "will change", and commit the page.

Compare with the [answer](../answers/README.md#review-with-a-rubric). For the review of one change in GitHub, see [code review](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/professional-workflows/08-code-review/README.md).

## Summary

A rubric makes the reviewer look, and three possible answers make you decide: changed, will change, will not change. Record all of them, also the uncomfortable ones.

## Navigation

[Guide](../../../README.md) · [Previous: The Demonstration](../the-demonstration/README.md) · [Next: Closing Version 1.0.0](../closing-version-one/README.md)
