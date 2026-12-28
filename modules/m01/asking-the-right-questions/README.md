# Asking the Right Questions

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Turn the doubts of a request into questions whose answers change the solution

## Prerequisites

[Your Working Rhythm](../../m00/working-rhythm/README.md), and the file `request.md` with Marina's message sorted into facts, wishes and doubts.

## Concepts

You have a list of doubts, and Marina has little time. Sending her everything is as bad as asking nothing: after the tenth question, the answers get short and careless. So choose.

For each doubt, imagine two different answers. If they lead to two different services, ask. If they lead to the same one, do not ask: decide, and write down what you decided.

Then write the question so that a person who runs a shop can answer it:

- **Ask about the work, not about the solution.** She knows what happens in the shop. You know what a database can do.
- **Ask about one thing at a time.** Two questions in one sentence usually receive one answer.
- **Do not suggest the answer.** "You don't need X, right?" receives a "right", and you learn nothing.

## Examples

Three doubts pass through the test of the two answers:

| Doubt | If the answer is A | If the answer is B | Ask? |
|---|---|---|---|
| What about boxes between two warehouses? | She wants to see them: a transfer has two steps and a new state | She does not: a transfer is one step | Yes |
| Do the spreadsheets stop? | They stop: someone types the first count, once | They stay: the two must be kept equal every day | Yes |
| Can a product code have small letters? | Yes: one rule about codes | No: another rule about codes | No, decide it |

Now the wording. The first doubt could become "should a transfer be atomic?", and Marina would not understand it. Ask instead: "When boxes leave North, what do you need to see until they arrive in South?"

## Expected results

Marina answers the two questions in one minute:

- Boxes: "No need to see them on the way. It is enough that they leave one side and enter the other."
- Spreadsheets: "Yes, they stop. On the first day we count everything and type the result."

Each answer removed work: a state that you will not build, and a synchronization that nobody will maintain. The second one also brought something new: the first count will be typed by a person, who can make mistakes. A good answer often opens another subject, so leave room for it.

## Common errors

Answering for the client: "she surely wants to see the boxes" costs a week when it is wrong. Asking for a solution: "do you want a mobile app?" always sounds good, so ask what she wants to decide with it. Keeping the answers only in your memory or in a chat: in a month, nobody will know why the transfer has one step.

## Safety

With a real client, ask before you publish the answers. How a shop loses products and who may correct the numbers is information about the business, even without names. Here everything is invented.

## Guided activity

The documents of your plan stay in `my-stockhouse/docs`. In `my-stockhouse`, create the folder with `mkdir docs`. Write in your language, and keep the names of the code in English.

1. For each doubt of `request.md`, write two possible answers and what each one changes. Remove the questions that change nothing.
2. Someone on the team prepared these four questions. Rewrite each one: "Do you need high availability?", "Should reservations have a TTL?", "You don't need charts, right?" and "Which roles and permissions do you want?"
3. Create `docs/requirements.md` with a table of two columns, question and answer, and only your questions filled in. Then open the [answer](../answers/README.md#asking-the-right-questions), where Marina replies, and complete the table with her words.

## Summary

Ask only when two answers lead to two different services. Ask about the work, in the client's words, and write the answer where the whole team can find it.

## Navigation

[Guide](../../../README.md) · [Next: Writing Requirements](../requirements/README.md)
