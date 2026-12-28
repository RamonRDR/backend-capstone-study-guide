# Your Working Rhythm

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Work in small steps with a branch, a test, a commit and a note of each decision

## Prerequisites

[Running the First Milestone](../running-the-first-milestone/README.md), with your change undone and the nine tests passing. If Git does not know your name yet, see [the first commit](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/getting-started/05-first-commit/README.md).

## Concepts

A long project rarely fails in one bad day. It fails when, after two weeks, nobody knows which of 40 changed files broke the service, or why a strange line exists. A small and boring cycle avoids both:

1. Say in one sentence what will be different.
2. Create a branch.
3. Write a test and see it fail for the reason you expect.
4. Make the smallest change that makes it pass, and run all the tests.
5. If you chose between two ways, write a note. Then commit.

If the sentence of step 1 needs an "and", it is probably two cycles. The note is for the person who asks "why?" in three months, who may be you. Three lines are enough: what you decided, the other option and the reason. M02 shows a more complete format for the large decisions.

## Examples

First, turn `my-stockhouse` into a repository. Create a file called `.gitignore` with what must stay out of it:

```text
.venv/
__pycache__/
.pytest_cache/
```

```bash
git init -b main
git add .
git status --short
git commit -m "chore: start from Stockhouse 0.1"
```

Now one real cycle. Someone copied the address with a space at the end. The service started, but was never ready, because PostgreSQL looked for a database whose name ends with a space. In one sentence: spaces around the address are ignored.

```bash
git switch -c trim-the-address
```

Add the test to the end of `tests/test_settings.py`, and run it before you change the service:

```python
def test_spaces_around_the_address_are_ignored():
    url = "postgresql+psycopg://ana:secret@localhost/stock"
    assert load_settings({DATABASE_URL: f" {url}\n"}) == Settings(url)
```

```bash
python -m pytest -q tests/test_settings.py
```

Then change one line in `app/settings.py`, and run all the tests:

```python
    url = environment.get(DATABASE_URL, "").strip()
```

There was a choice, so create `DECISIONS.md` with a note:

```markdown
## Spaces around the database address are ignored

- Other option: refuse the address with an error.
- Reason: a space at the end is invisible, and it is never part of a valid address.
```

```bash
git add .
git commit -m "fix: ignore spaces around the database address"
git switch main
git merge trim-the-address
```

## Expected results

`git status --short` must show 14 files and nothing from `.venv`. The test fails first, and the reason is the space at the start:

```text
E           RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
1 failed, 5 passed in 0.03s
```

After the change, everything passes:

```text
10 passed in 0.16s
```

Your version is now different from the milestone 0.1 of the guide, and that is fine. The checker still accepts it, because the contract did not change.

## Common errors

Writing the test after the change and never seeing it fail: a test that cannot fail also passes. One commit called "changes" at the end of the day: you cannot undo half of it. A note that says what the code already says: write the reason and the option that you refused.

## Safety

Read `git status` before each commit, above all the first one. A password that enters the history stays there even after you delete the file. The address of this guide is public and fictional, but build the habit with it.

## Guided activity

1. Remove the words `and start with {PREFIX}` from the error message in `app/settings.py`, and run the tests. What does the result tell you?
2. Do one complete cycle: a branch, a test that fails while the words are missing, the message back in place, all tests passing and a commit.
3. Someone plans one commit: "add the products table, rename a variable, fix the health check and update the README". Split it into cycles and say which one needs a note.

Compare with the [answer](../answers/README.md#your-working-rhythm).

## Summary

One sentence, one branch, one test that fails first, one small change, one commit, and a note when there was a choice. Your repository is ready for the next module.

## Navigation

[Guide](../../../README.md) · [Previous: Running the First Milestone](../running-the-first-milestone/README.md)
