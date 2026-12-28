# Design and Decisions

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Short forms to decide, write the reason and review the design before it becomes code.

## Decision record

Keeps one decision, what was refused and what it costs. It answers "why is it like this?" months later.

**Syntax**

```text
# NUMBER. The decision in one sentence
Status: accepted, DATE
Context / Options / Decision / Consequences
```

**Example**

```text
# 0002. Keep the balance beside its history
Context:      R2 asks for the balance at every sale, and R7 asks for an explanation of it.
Options:      only the balance; only the history; both
Decision:     both, changed in the same transaction
Consequences: the two can disagree, and queries/disagreements.sql finds it
```

**Caution:** Do not rewrite an old page when the decision changes. Write a new one that says which page it replaces.

**Learn:** [Decision Records](../../modules/m02/decision-records/README.md) · [Documentation](https://adr.github.io/)

## Alternatives table

Compares options by the same requirements, so that the choice does not depend on taste.

**Syntax**

```text
| Option | REQUIREMENT | REQUIREMENT | Cost |
```

**Example**

```text
| Option | R2: read the balance | R7: explain it | Cost |
| Only the balance | Fast | No | A wrong number has no explanation |
| Only the history | Slower with each row | Yes | There is no row to lock |
| Both | Fast | Yes | The two can disagree |
```

**Caution:** An option that nobody would choose proves nothing. Compare at least two that could really win.

**Learn:** [Choosing Between Options](../../modules/m02/choosing-between-options/README.md) · [Documentation](https://adr.github.io/madr/)

## Data dictionary

Gives one name to each idea, the same in the code, in the database and in the API.

**Syntax**

```text
| Name | Meaning | Not called |
```

**Example**

```text
| balance | How many units of one product are in one warehouse now | stock, amount |
| movement | One change of a balance: positive when units enter, negative when they leave | transaction, operation |
```

**Caution:** Two names for one idea become two columns. The column "Not called" stops that early.

**Learn:** [Naming the Domain](../../modules/m02/naming-the-domain/README.md) · [Documentation](https://www.postgresql.org/docs/17/sql-comment.html)

## Layer rule

Says which file may import which library. A test reads the imports, so the rule does not depend on memory.

**Syntax**

```python
FORBIDDEN = {"FILE.py": {"MODULE", "MODULE"}}
```

**Example**

```python
# tests/test_layers.py, shortened
DATABASE = {"sqlalchemy", "psycopg", "app.models"}
FORBIDDEN = {
    "routes.py": DATABASE,
    "rules.py": WEB | DATABASE | {"app"},
}
```

**Caution:** A new file without a line in the table would escape. Another test compares the table with the folder `app`.

**Learn:** [Layers and Dependencies](../../modules/m02/layers-and-dependencies/README.md) · [Documentation](https://docs.python.org/3/library/ast.html#ast.walk)

## Diagram as text

Draws the parts and their direction in a file that Git can compare. GitHub shows it as a drawing inside a block of the language `mermaid`.

**Syntax**

```text
flowchart LR
    PART --> PART
```

**Example**

```text
flowchart LR
    routes.py --> stock.py
    stock.py --> rules.py
    stock.py --> database.py
    database.py --> PostgreSQL
```

**Caution:** No test checks a drawing. Keep only the parts that rarely change, and let the layer rule prove the rest.

**Learn:** [Layers and Dependencies](../../modules/m02/layers-and-dependencies/README.md) · [Documentation](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)

## Resource and operation

Turns an action of the shop into a method, an address, a success status and its refusals.

**Syntax**

```text
| METHOD /resource | Success | Refusals |
```

**Example**

```text
| GET /products/{sku}/balances | 200 | 404, 422 |
| POST /transfers | 201 | 404, 409, 422 |
| POST /reservations/{id}/deliver | 200 | 404, 409, 422 |
```

**Caution:** A transfer is one operation. If the client had to send two movements, only one of them could arrive.

**Learn:** [Resources and Operations](../../modules/m02/resources-and-operations/README.md) · [Documentation](https://www.rfc-editor.org/rfc/rfc9110.html#section-9)

## Design walkthrough

Finds holes before the code. You play the computer with real numbers and use only what is written.

**Syntax**

```text
1. Write the state before.
2. Send the operation and follow each step.
3. Write the state after, and compare it with the expected one.
```

**Example**

```text
Before: North has 25 lamps, 20 of them set aside
Send:   POST /movements, a sale of 10
Expect: 409, 5 available, and nothing changes
Hole:   the steps compared 10 with the 25 of the balance
```

**Caution:** When you have to say "obviously", stop: you found something that nobody wrote. Walk the refusals too.

**Learn:** [Reviewing the Design](../../modules/m02/reviewing-the-design/README.md) · [Documentation](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews)

## contract.json

Keeps the contract that was promised to the clients. The code of today is compared with it.

**Syntax**

```bash
python tools/contract.py        # compare
python tools/contract.py save   # promise the contract of today
```

**Example**

```text
python tools/contract.py
0 breaking change(s).
```

**Caution:** `save` accepts everything, also a breaking change. Compare first, and read the difference in the review.

**Learn:** [Contract and Compatibility](../../modules/m02/contract-and-compatibility/README.md) · [Documentation](https://fastapi.tiangolo.com/how-to/extending-openapi/)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Requirements and Issues](../requirements-and-issues/README.md) · [Next: API Conventions](../api-conventions/README.md)
