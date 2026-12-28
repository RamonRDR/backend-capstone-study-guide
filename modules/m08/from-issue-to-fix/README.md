# From an Issue to a Fix

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Reproduce a defect from an issue, fix it with a regression test and explain it in the pull request

## Prerequisites

[Diagnosing a Failure](../diagnosing-a-failure/README.md), with the changes undone and the service running with the right address.

## Concepts

Users do not report causes. They report what they saw, in their words, often with a wrong guess. The path from there to the delivery has six steps, and skipping one always costs later:

1. Read the issue, and separate what was seen from what was guessed.
2. Repeat the failure with the fewest steps.
3. Write a test that fails for that reason.
4. Repair the cause, in the smallest change.
5. Ask about the data that the defect already left behind.
6. Explain it to whoever reviews and to whoever complained.

The fifth one is the most forgotten. New code protects new rows. The old ones stay as they are until someone decides.

## Examples

This issue arrived:

```markdown
# Bruno cannot log in

Bruno started at the counter today. I added the account myself and it said "Done."
The password is right, we typed it five times. I think the server is blocking new people.

Marina
```

Seen: the account was added, the command said "Done.", the login fails. Guessed: the server blocks new people. Repeat it. The command asks for a password: type `practice-only`, only because this is practice:

```bash
python -m app.users add Bruno seller
python call.py nobody POST /login username=Bruno password=practice-only
python call.py nobody POST /login username=bruno password=practice-only
```

The answers, shortened, on Linux with PostgreSQL 17 in Docker:

```text
Done.
422 ... "errors":[{"field":"username","message":"String should match pattern '^[a-z0-9]+([.-][a-z0-9]+)*$'"}]} ca54e676e9c3c094
401 ... "detail":"The user or the password is wrong."} 6088d756a65dd92f
```

The 422 is the clue: the password was never compared. The login refuses capital letters, and the command accepts them. Two places have a rule for the same name, and only one of them is written down. Your review of M05 may already have it as a small open item. Now someone paid for it.

Write the regression test in `tests/test_access.py`, before `test_without_the_database_nobody_enters`. It says that the two places agree, and not only that "Bruno" is refused:

```python
@pytest.mark.parametrize("name", ["Bruno", "bruno silva", "bruno.", "a" * 41, ""])
def test_a_name_that_could_never_log_in_is_refused(session, shop, engine, name):
    """The command and the login must agree. Bruno was added, and could not enter."""
    assert log_in(shop, name, "a long enough one").status_code == 422
    with pytest.raises(SystemExit, match="small letters"):
        users.add(engine, name, "seller", "a long enough one")
```

## Expected results

`python -m pytest -q tests/test_access.py` fails for the right reason. Shortened:

```text
E       Failed: DID NOT RAISE SystemExit
FAILED tests/test_access.py::test_a_name_that_could_never_log_in_is_refused[Bruno]
5 failed, 17 passed in 5.22s
```

The first `assert` passed: the login already refuses all five. Only the command is wrong. Now the rule goes to one place. In `app/rules.py`, below `SELLER, MANAGER`:

```python
USERNAME, LONGEST_NAME = r"^[a-z0-9]+([.-][a-z0-9]+)*$", 40  # who adds a person and who logs in follow the same rule
```

In `app/schemas.py`, import the two names from `app.rules` and use them in `Login`:

```python
    username: Annotated[str, Field(max_length=LONGEST_NAME, pattern=USERNAME, examples=["ana"])]
```

In `app/users.py`, import `re` and the same two names, and begin `add` with the check:

```python
    if len(username) > LONGEST_NAME or not re.fullmatch(USERNAME, username):
        raise SystemExit(f"A name has small letters and numbers, with . or - between them, up to {LONGEST_NAME}.")
```

## Common errors

Repairing the symptom: changing "Bruno" to "bruno" by hand closes the issue, and Carla has the same problem tomorrow. Writing the test after the repair: you never saw it fail. Copying the pattern into `users.py`: two copies agree until someone changes one. Bringing an unrelated improvement in the same change: the reviewer cannot see the repair.

## Safety

To repeat a failure, never ask a person for their password. Use an account of your own, in the practice database. An issue also stays readable for years, so it has the number of the request and not a token or a real name.

## Guided activity

1. Run the whole suite. The new test passes and an old one, `test_the_command_adds_and_disables`, fails. Is it a new defect? Read its last lines, say what they really protect, and repair the test without losing it.
2. Bruno still exists in your database. Save this as `names.sql`, run it with `python tools/sql.py names.sql`, and decide what happens to the row: rename it, disable it, or let a migration change all of them to small letters. Then do it, and log in:

```sql
-- People whose name the login can never accept, and what each one already did.
SELECT u.id, u.username, u.active, lower(u.username) AS suggestion,
       (SELECT count(*) FROM movements AS m WHERE m.user_id = u.id) AS movements,
       EXISTS (SELECT 1 FROM users AS other WHERE other.username = lower(u.username)) AS taken
FROM users AS u
WHERE u.username !~ '^[a-z0-9]+([.-][a-z0-9]+)*$'
ORDER BY u.id;
```

3. Add the defect to `tools/defects.json`, and run `python tools/judge.py "never log in"`:

```json
{"name": "a name that can never log in is accepted", "file": "app/users.py", "old": " or not re.fullmatch(USERNAME, username)", "new": ""}
```

4. Write the text of the pull request, with what happened, the cause, the change, the proof and what whoever runs the service must do. Then write two sentences for Marina. Save them in a file if you do not use GitHub.

Compare with the [answer](../answers/README.md#from-an-issue-to-a-fix). For more practice, see [reproducing a defect](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m06/reproducing-a-defect/README.md).

## Summary

Separate what was seen from what was guessed, repeat it, see a test fail, repair the cause in one place, take care of the old rows and explain it. The defect is closed when the person who complained can work.

## Navigation

[Guide](../../../README.md) · [Previous: Diagnosing a Failure](../diagnosing-a-failure/README.md) · [Next: Documentation for the Next Person](../documentation-for-the-next-person/README.md)
