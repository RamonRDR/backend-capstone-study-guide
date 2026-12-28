# Defect from an Issue

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Fix a defect starting only from the issue of a user and leave a regression test.

**Level:** Junior · **Time:** 2-3 hours · **Before:** [From an Issue to a Fix](../../modules/m08/from-issue-to-fix/README.md)

## Context

Bruno sells in the warehouse South. This morning he opened an issue:

```text
#31 The system eats our switches. URGENT

We have 8 switches in South, I counted them twice. The screen says 8 and
only 3 available. Nobody in South set anything aside, we do not even have
a paper for it. A customer wanted 6, so I said no and they went away.

Then Ana told me to try anyway. I sold the 8 at once AND IT WORKED. So the
sale does not look at what is set aside any more, and anyone can sell units
that are promised to someone. Please stop the sales until this is repaired!

After that the screen said MINUS 5 available. Minus five switches??

In North the numbers are always right.
```

Marina asks two things: "Do I have to stop the sales now?" and "What do I tell the customers who went away?". There is no other information. The whole suite of the project passes.

## Requirements

1. Before you open the code, write in a file `issue-31.md` what Bruno saw, what he guessed, and what you would still like to ask him.
2. Repeat the failure in a schema of your own, with the fewest requests. The issue leaves out one fact that you need. Write it down when you find it.
3. Add a regression test to `tests/test_catalog.py`. It fails with the code of the start, for the reason of the issue, and passes with the repair.
4. Repair the cause, in the smallest change. In each warehouse, what the screen shows as available is exactly what a sale accepts, to the last unit.
5. Decide whether the defect left wrong rows behind, and prove your answer with a query.
6. Finish `issue-31.md` with the text of the pull request, an answer to Bruno and one to Marina, each with at most four sentences.

## Start

In a terminal with the environment and the two variables of your Stockhouse, from the folder of the guide:

```bash
python practice/exercise.py start m09/defect-from-an-issue ../defect-from-an-issue
cd ../defect-from-an-issue
git init
git add -A
git commit -m "chore: start the project"
```

To try it by hand, give the project a schema of its own, as you did with `lab` in [Rules in the Database](../../modules/m03/rules-in-the-database/README.md), so that its migrations never reach the data of your `my-stockhouse`. In Bash:

```bash
python tools/sql.py "CREATE SCHEMA issue31"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dissue31"
python -m alembic upgrade head
python -m app.seed
```

In PowerShell, the second line is `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dissue31"`. Copy `call.py` from your `my-stockhouse` to send requests. When you want to check your work, go back to the folder of the guide:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/defect-from-an-issue ../defect-from-an-issue
```

Several files of `app/` begin with a line that says that the project has one defect on purpose. The line is there for safety and is not a clue. Do not compare the folder with the milestone: in a real job there is no correct copy to look at.

## What the checker sees

It compares the screen with the sale in both warehouses, with reservations in one, in the other and in both, and with a product that never reached South. Then it runs `tests/test_catalog.py` with your repair, and once more with the defect put back. In the second run, something must fail.

It does not read `issue-31.md`, and that file is half of the work. Ask someone who does not program to read your answer to Bruno. Then use the rubric, and only after that the [solution](solution/README.md).

## Rubric

| Point | 0: missing | 1: with holes | 2: solid |
|---|---|---|---|
| Reading | The guess became the task | Facts and guesses are separated after the repair | Separated before, with the missing fact named |
| Test | It was written after the repair | It fails, with units in only one warehouse | It fails for the reason of the issue, with units and reservations in both |
| Repair | It hides the negative number | It corrects the cause and brings other changes | Only the cause, in one place |
| Answers | "It is fixed" | Right, with technical words | Bruno knows what he can trust now, and Marina has a decision about the sales |

## Extensions

1. The suite had 204 tests, and none of them noticed. Why? Look for the test that came closest.
2. Two queries calculate "available": one for the screen and one for the sale. How would you prevent them from disagreeing again?

---

[Guide](../../README.md) · [Solution](solution/README.md) · [Previous: Low Stock Report](../low-stock-report/README.md) · [Next: Expiring Reservations](../expiring-reservations/README.md)
