# Inherited Service Rescue

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Take over a service with defects, order the work by risk and deliver it stable.

**Level:** Senior · **Time:** 9-14 hours · **Before:** [Basic Security Review](../../modules/m05/basic-security-review/README.md), [Closing Version 1.0.0](../../modules/m08/closing-version-one/README.md)

## Context

Another team worked on Stockhouse after version 1.0 and then left. They added returns, a list of people and a search by name. Nobody can answer questions about it, and Marina has no more patience: "The stock of lamps grew after two returns, and nobody bought any. Ana recorded a return, and the units never came in. The list of returns gets slower each week. The search breaks with the bulbs of O'Neill. And yesterday the new version stopped in the middle of the installation, but on the computer of the team it worked."

Those are the complaints. There are at least ten defects, and the worst one is not in the list, because nobody noticed it. The suite passes completely. Your job is to find what is wrong, decide the order, and deliver a version that Marina can trust, without writing everything again.

## Requirements

The plan comes first, and then the behaviour that the service must have:

1. Fill in `RESCUE.md` before you change any code. Each defect has a place in the order, who loses with it, whether the damage can be undone, and the evidence that you saw. No `TODO` stays in the file.

2. `POST /returns` receives `sale`, `quantity`, `reason` (`damaged` or `unwanted`) and an optional `note`. Everyone who is logged in may use it. The answer is 201 with `recorded` (always `true`), `id`, `sale`, `quantity` and `balance`, and the movement has the reason `return`.

3. All the returns of a sale together never pass what was sold, also when two arrive at once. The refusal is 409, `/problems/not-enough-units`, with `available`. A sale that does not exist is 404, `/problems/not-found`. A movement that is not a sale, or a quantity below 1, is 422, `/problems/invalid-request`.

4. A return that fails halfway leaves nothing behind, and its answer is an error.

5. `GET /returns` answers `items` (`id`, `sale`, `sku`, `quantity`, `reason`, `note`) and `next`, with the newest first, and receives `after` and `limit`, from 1 to 100. The number of queries does not grow with the page.

6. `GET /people` is only for a manager; anyone else receives 403, `/problems/not-allowed`. Each item has `username`, `role` and `active`, and nothing else, in the order of `username`.

7. `GET /products/search?name=` looks for the text exactly as it was typed, in any part of the name. Capital letters make no difference, and no character is special.

8. In the shop, no error tells the client what happened inside, not even with `STOCKHOUSE_DEBUG=1`. The `note` of a customer never reaches the log.

9. The migrations work in a shop that already has returns. The old ones receive the reason `not-recorded`.

10. Your tests are in `tests/test_returns.py` and `tests/test_people.py`, and they fail with the code of the previous team.

## Start

In a terminal with the environment and the two variables of your Stockhouse, from the folder of the guide:

```bash
python practice/exercise.py start m09/inherited-service-rescue ../inherited-service-rescue
cd ../inherited-service-rescue
git init
git add -A
git commit -m "chore: start the project"
```

To try it by hand, give the project a schema of its own, as you did with `lab` in [Rules in the Database](../../modules/m03/rules-in-the-database/README.md), so that its migrations never reach the data of your `my-stockhouse`. In Bash:

```bash
python tools/sql.py "CREATE SCHEMA rescue"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Drescue"
python -m alembic upgrade head
python -m app.seed
```

In PowerShell, the second line is `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Drescue"`. Copy `call.py` from your `my-stockhouse` to send requests. When you want to check your work, go back to the folder of the guide:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/inherited-service-rescue ../inherited-service-rescue
```

The previous team also changed seven files of `app/`. Compare the folder with `stockhouse/1.0` before you read anything else, because the difference is the whole inheritance. Then use each new operation twice: once right, and once as a tired person would. This is the installation that stopped, on a small scale:

```bash
python call.py ana POST /returns sale=2 quantity=1 reason=unwanted
python -m alembic downgrade 0005
python -m alembic upgrade head
```

## What the checker sees

It tries each behaviour above: returns in parts, two at once with the order decided by the test, a failure in the second half, a search with special characters, an error in the settings of the shop, and the migration with a row in the table. Then it runs your tests, and puts back the old `app/returns.py` to see whether they notice.

Of `RESCUE.md` it sees only that no `TODO` is left. The order, the reasons and what you do today, before any correction, are half of this project, and only the rubric judges them. Ask another person to read the plan and to attack the order.

## Rubric

| Point | 0: missing | 1: with holes | 2: solid |
|---|---|---|---|
| Order | The order of the complaints, or of the files | By severity, without saying who loses | By damage, by what cannot be undone, and by what blocks the rest |
| Evidence | "The code looks wrong" | Some defects were seen happening | Each defect has a request, a query or a line that shows it |
| Today | It waits for the corrections | It closes something, without saying what the shop does meanwhile | It stops the damage in minutes, and the shop knows how to work until the delivery |
| Restraint | Everything was written again | Corrections mixed with changes of taste | Small changes, and a list of what stays with the reason |
| Old data | Nobody mentions it | It says that there may be wrong rows | It has a query for the candidates, and a person who decides |

## Extensions

1. Marina asks: "Were our passwords stolen?" Write the answer in five sentences that she understands, without promising what you cannot know.
2. The previous team had a suite that passed. Which three rules of review would have stopped most of these defects?
3. A damaged lamp came back, and today it returns to the units that can be sold. Is that a defect? Whose decision is it?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Table Change without Data Loss](../table-change-without-data-loss/README.md) · [Next: Your Own Service](../your-own-service/README.md)
