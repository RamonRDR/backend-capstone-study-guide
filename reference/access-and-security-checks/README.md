# Access and Security Checks

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Who may do what, what may come in and what must never appear. All of it is for your own service.

## Role table

Lists each operation, what each role may do and who decided it. The tests of the access start from it.

**Syntax**

```text
| Operation | Nobody logged in | ROLE | ROLE | Decided by |
```

**Example**

```text
| Operation | Nobody logged in | Seller | Manager | Decided by |
| Record a purchase or a sale | No | Yes | Yes | Marina |
| Record a correction | No | No | Yes | Marina: only managers (R6) |
```

**Caution:** A cell that nobody decided is a question for the client, not a choice for the code.

**Learn:** [Who May Do What](../../modules/m05/who-may-do-what/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## Closed by default

Asks for a token in every route of a router, also in the one that someone adds tomorrow.

**Syntax**

```python
router = APIRouter(dependencies=[Depends(CHECK)])
```

**Example**

```python
# app/routes.py
public = APIRouter()
private = APIRouter(dependencies=[Depends(someone)], responses=refusals(401))
```

**Caution:** A route in the wrong router is still open. A test calls each operation of the contract without a token and expects 401.

**Learn:** [Permission on Each Operation](../../modules/m05/permission-on-each-operation/README.md) · [Documentation](https://fastapi.tiangolo.com/tutorial/bigger-applications/)

## hashlib.scrypt

Keeps a password as a slow hash with its own salt. A copy of the table does not give the passwords, and each guess costs memory and time.

**Syntax**

```python
hashlib.scrypt(password, salt=SALT, n=COST, r=BLOCK, p=ROUNDS)
```

**Example**

```python
# app/access.py
N, R, P = 2**14, 8, 5
salt = salt or secrets.token_hex(16)
return salt + "$" + hashlib.scrypt(password.encode(), salt=salt.encode(), n=N, r=R, p=P).hex()
```

**Caution:** SHA-256 alone is too fast for a password. For a long random token it is enough, and Stockhouse uses it there.

**Learn:** [Adding Login to the Service](../../modules/m05/adding-login/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

## extra="forbid"

Refuses a field that the API does not know, and does not accept "10" where a number is expected.

**Syntax**

```python
model_config = ConfigDict(extra="forbid", strict=True)
```

**Example**

```json
{"type": "/problems/invalid-request", "status": 422,
 "errors": [{"field": "quantity", "message": "Input should be a valid integer"},
            {"field": "discount", "message": "Extra inputs are not permitted"}]}
```

**Caution:** A field that is ignored in silence misleads the client, who believes in a discount that never existed. Add limits of size and range too.

**Learn:** [Limiting What Comes In](../../modules/m05/limiting-input/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## git log -S

Finds the commits that brought a text into the project or took it out. Use it to check whether a secret was ever committed.

**Syntax**

```bash
git log -S "TEXT" --oneline --all
```

**Example**

```bash
# The public password of the practice, which may appear
git log -S "practice-only" --oneline --all
```

**Caution:** The text that you search stays in the history of the terminal, so search only a part of a real secret. If you find one, change it: removing the line does not remove it from the old commits.

**Learn:** [Secrets of the Service](../../modules/m05/secrets-of-the-service/README.md) · [Documentation](https://git-scm.com/docs/gitdiffcore#_diffcore_pickaxe_for_detecting_additiondeletion_of_specified_string)

## STOCKHOUSE_ENVIRONMENT

Turns on the practice rules, which accept the public password and the sample people. Without it, the service is strict.

**Syntax**

```bash
export STOCKHOUSE_ENVIRONMENT=practice      # Bash
$env:STOCKHOUSE_ENVIRONMENT = "practice"    # PowerShell
```

**Example**

```text
(without the variable, in one line)
RuntimeError: The password in STOCKHOUSE_DATABASE_URL is public. Choose another one,
or set STOCKHOUSE_ENVIRONMENT=practice on your own machine
```

**Caution:** Never set `practice` in the shop to make the error go away. The service knows only this one bad password, and does not say that another one is good.

**Learn:** [Configuration per Environment](../../modules/m07/configuration-per-environment/README.md) · [Documentation](https://docs.python.org/3/library/os.html#os.environ)

## python -m app.users

Adds or disables a person, on the machine of the service. No route does it, so nobody can do it from the network.

**Syntax**

```bash
python -m app.users add NAME ROLE
python -m app.users disable NAME
```

**Example**

```text
python -m app.users add Bruno seller
A name has small letters and numbers, with . or - between them, up to 40.
```

**Caution:** The command asks for the password and never receives it as an argument, because the terminal keeps a history. A person is disabled and not deleted: the history points to the row.

**Learn:** [From an Issue to a Fix](../../modules/m08/from-issue-to-fix/README.md) · [Documentation](https://docs.python.org/3/library/getpass.html#getpass.getpass)

## Author of a change

Records which account made each movement. Only a manager sees the name, in the field `by`.

**Syntax**

```sql
user_id integer REFERENCES users (id)
```

**Example**

```text
SELECT m.id, m.reason, u.username FROM movements AS m LEFT JOIN users AS u ON u.id = m.user_id ...
id  reason      username
7   sale
8   sale        ana
9   correction  marina
```

**Caution:** Leave old rows empty. An invented author looks like a fact. And a shared password takes the value away from the record.

**Learn:** [Recording Who Did It](../../modules/m05/who-did-it/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## Open risk line

Says what is not protected yet and until when it can wait. An open risk that is written can be decided.

**Syntax**

```text
| Risk | Today | Before what must it be solved |
```

**Example**

```text
| Guessing passwords without a limit | Each guess costs time and 16 MiB, and nothing counts them | Before anyone outside the shop reaches the service |
| The traffic is not encrypted | The service speaks HTTP and is only for this machine | Before it leaves this machine |
```

**Caution:** These two are still open in 1.0. Do not open the service to a network before they are solved.

**Learn:** [Basic Security Review](../../modules/m05/basic-security-review/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Transactions and Concurrency](../transactions-and-concurrency/README.md) · [Next: Testing Patterns](../testing-patterns/README.md)
