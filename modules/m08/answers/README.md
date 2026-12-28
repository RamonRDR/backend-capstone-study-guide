# M08: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Logs That Answer Questions

1. One good set of decisions:

| Field | Decision | Reason |
|---|---|---|
| Body | No | In the login, the body has the password |
| `reference` | No | It should be the number of an order, but one day someone types the name of a customer |
| `sku` | Possible | It names no person. Stockhouse leaves it out until a real question needs it |
| Username | No | The `id` is enough to find the person, and only for who may read the table |
| `type` | Possible | The service writes it, not the client, and it separates the refusals that share the 409 |

The two "possible" ones are choices. Your answer is good if it asks two things: can the client put anything in this field, and which question would it answer?

2. You can say: it was 08:17:59 UTC, it was the account of Ana, `POST /movements` was refused with 409, and the service was working. You cannot say which product or how many units, nor which of the refusals with 409 it was. The database does not know either, because a refused sale leaves no row. Only the answer that Ana saw had it. For an accepted sale, the time and the user find the row in `movements`, with the product and the quantity.

3. The search finds two different requests with one number, so the number identifies nothing. The client could also write an email there, and it would enter the log. `test_the_number_is_ours_and_never_repeats` fails. In this run (shortened):

```text
{"time": "2026-12-28T08:18:28.880+00:00", ... "request": "9f2c41d07be35a18", "method": "GET", "route": "/products", "status": 401, "ms": 5}
{"time": "2026-12-28T08:18:28.888+00:00", ... "request": "9f2c41d07be35a18", "method": "GET", "status": 404, "ms": 1}
```

The second line has no `route`, because the address does not exist, and the log does not copy what someone invented.

4. The judge says `caught`. A good record names the option that you refused, such as keeping the log of uvicorn, and admits the cost: some questions have no answer in the log. The one of the guide, in English, is [0010](../../../stockhouse/1.0/docs/decisions/0010-one-line-for-each-request.md).

[Back to the lesson](../logs-that-answer-questions/README.md)

## Diagnosing a Failure

1. The layer is the migration. The login answers 500, which looks like a defect in the code, and the log agrees:

```json
{"time": "2026-12-28T08:18:44.426+00:00", "level": "error", "event": "defect", "request": "cf8d847148250313", "error": "ProgrammingError", "where": "routes.py:63 > access.py:51"}
```

But whoever follows the order never opens `access.py`. The second question already answered:

```text
503 {"status":"database not migrated"} 092a846b98122931
```

First thing to do: check that the address names the database that you think. Then look at why the migration did not run, before you run it. An empty database in the place of the real one has the same symptom, and migrating it would only hide the mistake.

2. The layer is the rule. Everything is healthy, and the log has a line with 409 and the level `info`: for the service, nothing is wrong. The evidence is in the answer, which contradicts itself:

```text
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"65 units of CABLE-10 are available in NORTH.","available":65} 63f6368ebea7be18
```

First thing to do: compare with `docs/acceptance.md`. "North has 25 lamps, withdraw 25: accepted". The refusal is wrong, so this is a defect, and `test_the_last_unit_can_be_sold` fails too. No log finds this kind of failure. A person does.

3. The layer is the request: ready answers 200, and one operation answers 500 for one product. The number in the answer finds the line, with your own line numbers:

```json
{"time": "2026-12-28T08:19:06.354+00:00", "level": "error", "event": "defect", "request": "d3419d7cd1c0ad26", "error": "IndexError", "where": "routes.py:98 > catalog.py:88 > catalog.py:45"}
```

First thing to do: ask what the switches have that the lamps do not. They have no movements, so the list is empty and has no last item. Line 45 is the place, and "an empty list" is the cause. Now, and only now, open the code and write the test.

Your notes are good if someone else could reach the same layer with them, and if no line begins with "I think".

[Back to the lesson](../diagnosing-a-failure/README.md)

## From an Issue to a Fix

1. It is not a new defect. The end of the old test used a name with 41 letters to make PostgreSQL refuse, and checked that the error does not show the hash of the password. Now the command refuses the name before the database sees it. The protection of the hash is still needed, so the test goes directly to the database. Import `transaction` from `app.database`, and change the end:

```python
    with pytest.raises(DataError) as error, transaction(engine) as session:  # the name is too long for the column
        session.add(User(username="a" * 41, role="seller", password=access.hash_password("a long enough one")))
    assert "$" not in str(error.value)  # it separates the salt from the hash
```

```text
204 passed in 14.93s
```

Your number is larger if you kept tests of your own. Deleting the old lines would also give a green suite, with one protection less.

2. Rename it here:

```text
id  username  active  suggestion  movements  taken
3   Bruno     True    bruno       0          False
(1 rows)
```

```bash
python tools/sql.py "UPDATE users SET username = 'bruno' WHERE username = 'Bruno'"
python call.py nobody POST /login username=bruno password=practice-only
```

There is one row, the name `bruno` is free, and the password continues to work, because its hash does not depend on the name. Disabling would also be correct, but Bruno would need another account. A migration for all of them is the worst choice: with a `bruno` and a `Bruno`, it stops at the unique rule, or someone must decide which of two people keeps the name. One row deserves a person who looks. Tell Bruno the new name, and delete `names.sql`.

3. The judge finds it with your new test:

```text
caught  a name that can never log in is accepted
        FAILED tests/test_access.py::test_a_name_that_could_never_log_in_is_refused[Bruno]
1 of 1 defects caught.
```

4. An example. The number 12 is invented:

```markdown
# fix: refuse a name that could never log in

Fixes #12.

**What happened.** `python -m app.users add Bruno seller` said "Done.", and Bruno could not log in.

**Cause.** The login accepts only small letters. The command accepted anything. The rule existed in one of the two places.

**Change.** The rule is now `rules.USERNAME`, and both use it. The command says which letters it accepts.

**Proof.** `test_a_name_that_could_never_log_in_is_refused` failed for five names before the change. Suite: 204 passed.

**Before delivering.** People added with a wrong name stay in the database. The query below lists them. Rename each one by hand and tell the person. (The query goes here.)

**Not here.** The login does not turn "Bruno" into "bruno". That would change the contract, and nobody asked for it.
```

And for Marina: "Bruno can log in now, with `bruno` in small letters and the same password. The command accepted a name that the login refuses; from now on it warns you at once, and nobody was being blocked."

A good text can be understood without opening the code, has a proof that someone can repeat, says what the change does not do, and does not forget the old rows. On GitHub, the word [Fixes](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue) with the number closes the issue when the pull request enters the default branch.

[Back to the lesson](../from-issue-to-fix/README.md)

## Documentation for the Next Person

1. This copy has the tables and no rows. The count says 0. The history of the lamps is empty. And the dangerous one:

```text
product_id  warehouse_id  balance  history
(0 rows)
```

"No disagreement" is also the answer of an empty database, where nothing can disagree. A check that passes with nothing inside needs a second one that counts. So the page asks for the count, and says to compare it with the original.

2. Some lines of a good table of symptoms:

| What you see | Where to look | Usual cause |
|---|---|---|
| The service does not start | The last line of its output | A setting is missing, and the message names it |
| 503, `database unavailable` | The field `reason` in the log | The database stopped, or the password is wrong |
| 503, `database not migrated` | The address, and then the output of the migration | The wrong database, or a migration that failed |
| 500 | The line `defect` with the same number | A defect: open an issue with the number |

The complete pages of the guide, in English, are the [README](../../../stockhouse/1.0/README.md) and the [operation page](../../../stockhouse/1.0/docs/operation.md). The second one is written for the rehearsal of the shop, with containers. If you run without Docker, your commands are different, and that is right: the page describes your service.

3. An invented example of the notes:

| Where the person stopped | What was repaired |
|---|---|
| Got 401 in `GET /products`, and did not know that a login was needed | The README now says it, with the user and where to put the token |
| Looked for "database" in the page, and it only said "PostgreSQL" | The table uses the words that appear on the screen |

A good test has at least one place where the person stopped. If there was none, look at whether you helped. Write down who tried and when. If it was only you, say so: Q3 asks for someone who never saw the project, and it stays open until then.

[Back to the lesson](../documentation-for-the-next-person/README.md)

## The Demonstration

1. A commented example, shortened:

| Minute | Marina learns | Step |
|---:|---|---|
| 0 | "You will know what you can still sell, and why the number is that one" | Only the sentence |
| 1 to 3 | The number of each place, and the sale that changed it | Balances, sale of 10, history |
| 4 to 5 | The 12 lamps cannot happen again | 10 set aside, sale of 6 refused with "5 available" |
| 6 | Only a manager corrects, with a name in the history | Ana refused, Marina accepted |
| 7 to 8 | What happens when it stops | The planned failure and the return |
| 9 | What is not there: app, charts, use from another computer | Only words, and the questions |

A good page has one idea for each line, a reason that comes from the message of Marina, the failure with its explanation, and the limits before the questions. The one of the guide, in English, is [demonstration.md](../../../stockhouse/1.0/docs/demonstration.md).

2. Keep the balances, the refused sale of 6, the failure with the return, and what is missing. The first three answer the loss that started the project and the fear of depending on it. The last one protects both of you. The corrections and the history can leave: offer them in the questions.

3. An example of each:

- "It can stop, as you saw. When it does, it says so and loses nothing, and you write on paper meanwhile, as we agreed."
- "Not today: it only answers on this machine, because the connection is not encrypted yet. That comes before any other computer uses it."
- "We return to the last copy of the data, and what came after it is typed again from paper. Today someone must make that copy by hand, and making it automatic is on the list for the first week."

4. Save the output of a good rehearsal in a file. If the service does not start, give yourself one minute, say so, and continue with the saved output, saying that it is from the rehearsal. Finding the cause is for later, with the number of the request. The real time is almost always longer than the plan, and the difference tells you what to cut.

[Back to the lesson](../the-demonstration/README.md)

## Review with a Rubric

1. One good answer for each comment:

- **Redis: will not change.** "Everybody" is not evidence. Tokens in PostgreSQL need no other server, and a disabled person loses them in the same transaction. The reason is in the decision about tokens. A measurement that shows a slow query would reopen it.
- **Two sales at the same time: changed**, but not the tests. The comment is wrong, because `tests/test_simultaneous.py` exists. It is also useful, because an honest reviewer did not find it. The README now has a line that leads to `docs/testing.md`.
- **The product is not in the log: both are defensible.** "Will not change: nobody has needed it yet, and the client receives the reason", or "will change, with the `type` of the refusal", which does not repeat anything that the client wrote. Saying "it is in the database" is wrong: a refused sale leaves no row.
- **The port: changed.** The table "If it does not start" now has the text of the error and the variable `STOCKHOUSE_DB_PORT`. It took little time, and it had cost the reviewer ten minutes.

2. What to look at must be an action, not an opinion. For example: "break one rule: does a test fail for that reason?", "try each operation without a token", "stop the database and find the cause using only `operation.md`", "is something missing that no page admits?". The complete table of the guide, in English, is in [review.md](../../../stockhouse/1.0/docs/review.md).

3. A good finished page has something seen in every line, at least one point below 2, no answer that only thanks or explains, a commit or an issue for each change, at least one refusal with a reason if you disagreed, and the name or the role of who filled it, with the date.

[Back to the lesson](../review-with-a-rubric/README.md)

## Closing Version 1.0.0

1. The three lines of the example show the first part. An example of what changed from the plan:

| First plan | What happened | Why |
|---|---|---|
| Products enter only with the sample data | `POST /products` and `POST /warehouses` | Nobody had asked how the first product enters |
| Withdraw from the balance | Withdraw from what is available | Units set aside were being sold |

And of what is missing:

| Missing | Who feels it | Why | Before what |
|---|---|---|---|
| HTTPS | Everyone, when another machine connects | The service answers only on this machine | Before it leaves this machine |
| A limit of wrong logins | Whoever has a weak password, and everyone when many arrive together | Nobody outside reaches it today | The same moment |
| A copy of the data that runs by itself | Marina, on the day of a broken disk | Today it is made by hand, and the restore was rehearsed | The first week of real use |
| Changing a forgotten password | Whoever forgets it | The review found it | The first day with real people |
| The app and the charts | The sellers | A list answers what to buy | After the first month, with the list in use |

A good closing has no requirement without a line, no "yes" without a proof, at least one "partly" or one missing item that is uncomfortable, and at least one thing that you would do in another way, such as writing the simultaneous test before the first sale. The one of the guide, in English, is [closing.md](../../../stockhouse/1.0/docs/closing.md).

2. An example, with your own date:

```markdown
## 1.0.0, 2026-12-28

- The first version that is delivered to Lumen Supplies. From here on, a breaking change goes to a new address, `/v2`.
- Every answer has a number in `X-Request-ID`. Send it when you report a problem.
- **Fixed:** a person added with a capital letter could never log in. The command now refuses the name and says which letters it accepts.
- For whoever runs the service: each request is one line of JSON in the log, and `docs/operation.md` says how to read it.
```

The new constant in `rules.py` and the new tests stay out: they matter to whoever changes the code, and Git tells that story. In `docs/delivery.md`, going from 1.0 back to 0.6 is possible, because no table changed.

3. On Linux with PostgreSQL 17 in Docker, the judge took 80 seconds with four cores. The end of each command:

```text
1.0.0
204 passed in 15.80s
16 of 16 defects caught.
Milestone 1.0, database running: 0 problem(s).
```

Your numbers are larger if you kept your own tests and your own defect of M06. The comparison names only what you changed on purpose, besides `__pycache__` folders. If the checker says that `X-Request-ID` is missing, it found an old copy of the service.

4. An example: "My project proves that I can take an unclear request to a delivered service. Anyone can check it: follow the README, run `python tools/judge.py`, and read in `docs/closing.md` what is missing. It does not prove that it supports many users, or how I work in a team, because I tested it on one machine and wrote it alone."

A good answer names a proof that a stranger can run and one limit. If your first sentence asked for more than the project shows, change the sentence and keep the project. This is where the path from the request to the delivery ends. What comes next, another client or another version, starts again with a message that is not clear.

[Back to the lesson](../closing-version-one/README.md)
