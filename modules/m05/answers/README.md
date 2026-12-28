# M05: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Who May Do What

1. `POST /movements`. A purchase, a sale and a correction use the same address, and the permission depends on the `reason` in the body. Keep this in mind: a check that looks only at the route cannot decide it.

2. A good table, after the replies of Marina:

| Operation | Not logged in | `seller` | `manager` | Decided by |
|---|---|---|---|---|
| `GET /health`, `GET /ready` | Yes | Yes | Yes | The team: whoever watches the service has no password |
| Log in | Yes | Yes | Yes | The team |
| Log out | No | Yes | Yes | The team |
| Read products, balances, movements and reservations | No | Yes | Yes | Marina |
| See who did each movement | No | No | Yes | Marina: a seller does not need to see who corrected |
| Purchase, sale, transfer, set aside | No | Yes | Yes | Marina |
| Record a correction | No | No | Yes | Marina: "only managers" |
| Release or deliver a reservation of someone else | No | Yes | Yes | Nobody, until the second question below |
| Add a product or a warehouse | No | No | Yes | Nobody, until the first question below |
| Add or disable a person | No | No | No | The team: only with a command, on the machine of the service |

3. Two questions with a concrete case, and what Marina replied:

- "A box arrives with a lamp that is not in the system. May the seller at the counter add it?" The reply: "No, only managers. Two sellers would create the same lamp twice."
- "Ana set 10 lamps aside and is at lunch. The customer arrives. May someone else deliver them?" The reply: "Yes. The customer does not choose who is at the counter."

Your table is good if every operation of the contract has a row, no cell is empty, a guess is never written as a decision of Marina, and each question can be answered without knowing what an API is.

[Back to the lesson](../who-may-do-what/README.md)

## Adding Login to the Service

1. and 2. Measured on Linux, before and after the simplification:

```text
ana: 190 ms, nobody: 190 ms
ana: 187 ms, nobody: 4 ms
```

The text is identical, and the clock tells which names exist. All the tests still pass, because they compare the text and not the time. A test of time would fail now and then on a busy machine, so the comment above `NOBODY` is the protection here: it explains the strange line to the next person who wants to simplify it.

3. One example, shortened: "We need to know who calls, passwords must survive a copy of the database, and a person who leaves must lose the access on the same day. For the password we compared SHA-256, which is too fast, Argon2id, which needs a dependency, and scrypt, which we chose. For the token we compared a signed one with a random one in a table, and chose the table. Each request makes one more query, and each login takes about 0.2 seconds and 16 MiB. If a second service needs to recognize the same people, we look at signed tokens again."

A good page names the requirement behind each choice, one option that you refused with its real advantage, a cost that you accept, and what would reopen the decision.

[Back to the lesson](../adding-login/README.md)

## Permission on Each Operation

1. It fails and names the route:

```text
E                   AssertionError: ('get', '/sold')
E                   assert 200 == 401
```

2. No. The route is closed, but the count is 13 and not 12:

```text
E       assert 13 == 12
```

The number is there for two reasons. If the loop found no operation, the test would pass without trying anything. And whoever adds a route must stop, open `docs/roles.md`, decide who may use it and only then change the number.

3. Everything passes, and the route is open: the test sees only what the contract shows. One way to close the hole is to refuse hidden routes, in a new file, `tests/test_routes.py`:

```python
from app.routes import private, public


def test_no_route_is_hidden_from_the_contract():
    assert [route.path for route in [*public.routes, *private.routes] if not route.include_in_schema] == []
```

With the hidden route, the list is `['/sold']` and the test fails. The milestone does not have this test. If you keep it, your totals in the next lessons have one test more. It still does not see a hidden route written directly in `app/main.py`. No test finds everything, so write down what yours does not see.

[Back to the lesson](../permission-on-each-operation/README.md)

## Limiting What Comes In

1. The four answers:

| Request | Status | Who refuses |
|---|---|---|
| marina buys 0 | 422, "The quantity must be at least 1." | `rules.py` |
| marina buys 2000000 | 422, "Input should be less than or equal to 1000000" | `schemas.py` |
| `sku=lamp-e27` | 422, the pattern of the code | `schemas.py` |
| Without a login, `discount=5` | 401 | The login |

In the last one, someone without a token learns nothing about the fields. A body that is too large is different: it receives 413 even without a token, because its size is checked before anything else.

2. "At least 1" comes from the business and depends on the reason: a correction may be negative. The rule needs that knowledge and must hold for any door, not only HTTP. "At most 1000000" is a protection of the service against absurd values. If Marina ever asks for a larger number, only the limit changes.

3. No limit stops it: the text is short and has only normal characters. The answer is 201, and personal data is now in the database. The contract asks for the number of an order, but only in a description. If the orders of Lumen follow a format, such as `ORDER-7`, ask Marina and turn it into a pattern. If they do not, explain it to the team and check the column now and then. A limit of shape cannot judge the meaning of a text.

[Back to the lesson](../limiting-input/README.md)

## Secrets of the Service

1. Found by `test_no_secret_is_kept_or_logged`. The object `body` writes all its fields when it becomes text, and the password is one of them.
2. Found by `test_a_wrong_body_does_not_come_back`: the `4711` comes back in the answer.
3. Not found. `caplog` sees only what goes through `logging`, and `print` writes directly to the terminal. This test looks at both places:

```python
import logging

from tests.test_access import log_in


def test_no_secret_is_printed(shop, caplog, capsys):
    caplog.set_level(logging.DEBUG)
    token = log_in(shop).json()["token"]
    shown = caplog.text + "".join(capsys.readouterr())
    assert "practice-only" not in shown and token not in shown
```

The milestone does not have it, so keep yours. With it, the suite has 141 tests.

The command fails because the name has 50 letters and the column holds 40. SQLAlchemy puts the values of the statement in the error, and among them are the salt and the hash of the new password (shortened here):

```text
[parameters: {'username': 'aaaaaaaaaaaa...', 'password': '619aebf27c4a5198...$4d7c40854ec0ab5c...', 'role': 'seller'}]
```

The hash is not the password, but it lets someone try guesses on their own machine, without your service. An unexpected error of the database inside the service writes the same kind of line in the log. In `app/database.py`, add [hide_parameters](https://docs.sqlalchemy.org/en/21/core/engines.html):

```python
    # hide_parameters keeps the values of a failed statement, such as the hash of a password, out of the error.
    return create_engine(url, pool_pre_ping=True, hide_parameters=True, connect_args={"connect_timeout": 3})
```

The end of the error now says:

```text
[SQL parameters hidden due to hide_parameters=True]
```

The cost is a log that says which statement failed, but not with which values. Milestone 0.4 has this argument too, and one of the tests that you copy in the next lesson needs it.

[Back to the lesson](../secrets-of-the-service/README.md)

## Recording Who Did It

1. The first command is refused, and the transaction also gives the tokens back:

```text
error: update or delete on table "users" violates foreign key constraint "movements_user_id_fk" on table "movements"
DETAIL:  Key (id)=(2) is still referenced from table "movements".
```

The second one answers `Done.` Ana cannot log in any more, the open tokens of that account stop at once, and `by` still shows `ana` in the sale. A person leaves, and what they did stays. This is why the row is disabled and never deleted.

2. In this run, marina made the corrections 10 and 11 before the service recorded names:

```text
id  change  username
3   -3
8   -5
9   5
10  -1
11  1
16  -1      marina
(6 rows)
```

Do not fill it in. The value of the column is that only the service writes it, from a token. If one name was written by hand, from memory, nobody can tell the others apart. If the information matters, write it in a note, with the source and the date. If you decide to fill it in anyway, you need a second column that says where the name came from.

3. The service stops between the two transactions: the stock changed, and no author was recorded. Or the second transaction fails, the client receives an error and sends the request again without a key: there are two changes and one author. In both cases the movement that matters most, the strange one, is the one without a name. A separate table is possible if the same transaction writes it.

[Back to the lesson](../who-did-it/README.md)

## Basic Security Review

1. An example of the protected part, shortened:

| Risk | What stops it | Test |
|---|---|---|
| Changing the stock without login | The private router | `test_no_operation_is_open_by_accident` |
| A seller hides a loss with a correction | The rule of the role, and the author of each movement | `test_only_a_manager` |
| A stolen copy of the database | Passwords with scrypt, tokens only as a hash | `test_no_secret_is_kept_or_logged` |
| A stolen token | It stops after one hour, at the logout, or when the person is disabled | `test_an_old_token_and_a_disabled_person_stop_working` |

And the open part, in order of risk:

| Risk | Today | When to solve it |
|---|---|---|
| Guesses without a limit | Each one is slow, nothing counts them, and many at once slow down everyone | Before anyone outside the shop reaches the service |
| The traffic is not encrypted | The service speaks HTTP and listens only on this machine | Before it leaves this machine: a proxy with HTTPS in front of it |
| The sample people have a public password | `python -m app.seed` creates them | Before real data: never load them there, or disable both |
| The limit of the column | It holds up to 2147483647. After about two thousand purchases of a million units, the next one answers 500 | When a product gets near it |
| `/docs` and `/openapi.json` are public | They show which operations exist, and no data | Accepted: the protection does not depend on hiding them |

You may have found more. One small example, which is also in `docs/security.md` of the milestone: `python -m app.users add Bruno seller` answers `Done.`, but the login accepts only small letters, so Bruno can never enter. It opens no door, and it wastes an afternoon. A good review also writes this kind of finding, at the end.

2. Yes. On your machine, all the open items can wait. In the shop, the traffic and the sample people go to the top, before the first day: anyone on the network could read a password, or enter as marina with the public one. Guesses come next, because a colleague can try them too. The column stays near the end.

A good review names a proof for each protection, admits at least one uncomfortable open item, says what happens today and not what is planned, and gives an order that you can defend.

3. All the tests pass, and the checker finds nothing wrong:

```text
Milestone 0.4, database running: 0 problem(s).
```

The comparison names only what you changed on purpose, such as the spaces around the address from M00, besides `__pycache__` folders. If the checker asks "Did you run python -m app.seed?", see whether Ana is active again.

[Back to the lesson](../basic-security-review/README.md)
