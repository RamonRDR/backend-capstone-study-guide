# Layers and Dependencies

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Decide which part may know which other and check that rule in the code

## Prerequisites

[Naming the Domain](../naming-the-domain/README.md), and `my-stockhouse` with its ten tests passing.

## Concepts

When a file imports another, it depends on it: a change there may break it here. In 0.1 this is easy to follow, because there are only four files. The service will grow, and if every file may import every other one, a new column in the database can force you to edit the routes.

A layer is a group of code with one responsibility and a rule about who it may know. Stockhouse starts with this rule:

| File | Responsibility | Must not know |
|---|---|---|
| `main.py` | Receive requests and answer | SQLAlchemy and Psycopg |
| `database.py` | Talk to PostgreSQL | FastAPI and `main.py` |
| `settings.py` | Read the environment | All the others |

The fourth file, `__init__.py`, holds only the version. The dependencies go in one direction: `main.py` knows the other two, and neither knows it back. The cost is that a simple feature touches two or three files. For a small script that would be too much. More layers would also be too much for this service today.

A rule that lives only in a document is forgotten in a hurry. This one can be a test. To see more layers in a larger application, read [service layer](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m03/service-layer/README.md), which is optional.

## Examples

Create `tests/test_layers.py`. The module `ast` of Python reads a file and lists its imports without running it:

```python
"""The rule of docs/decisions/0001: which part of the service may know which library."""
import ast
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1] / "app"
FORBIDDEN = {
    "main.py": {"sqlalchemy", "psycopg"},
    "database.py": {"fastapi", "app.main"},
    "settings.py": {"fastapi", "sqlalchemy", "psycopg", "app.main", "app.database"},
}


def imports(path: Path) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            found.add(node.module)
    return found


@pytest.mark.parametrize("name", FORBIDDEN)
def test_a_layer_does_not_know_the_forbidden_ones(name):
    wrong = [module for module in imports(APP / name) for banned in FORBIDDEN[name]
             if module == banned or module.startswith(banned + ".")]
    assert wrong == []
```

```bash
python -m pytest -q
```

It passes at once, because your code already obeys the rule. A test that you never saw fail proves little, so plant a violation. Add this line to the imports of `app/main.py`, and run the tests again:

```python
from sqlalchemy import text
```

## Expected results

First run, and then the one with the planted import, shortened:

```text
13 passed in 0.19s
```

```text
E       AssertionError: assert ['sqlalchemy'] == []
FAILED tests/test_layers.py::test_a_layer_does_not_know_the_forbidden_ones[main.py]
1 failed, 12 passed in 0.19s
```

The message names the file and the library. The other tests pass, because the service still works: the rule is about the next change, not about today. This was run on Linux with PostgreSQL 17 in Docker. Remove the planted line.

## Common errors

Creating empty folders called `services` and `repositories` because a large project has them: a layer without a rule is only a longer path. Removing a line from `FORBIDDEN` to make the test pass: that changes the decision, so it needs a reason. Forgetting to add a new file to the list: the test does not look at files that it does not know.

## Safety

One direction also limits what can leak. Only `database.py` handles errors of PostgreSQL, whose texts may carry names of tables or of the user. If the routes never see them, they cannot copy them into an answer by accident.

## Guided activity

Before each run, write whether the test will notice the change. Try one at a time and undo it.

1. In `app/settings.py`, add `from app.database import build_engine`.
2. In `app/main.py`, write `from sqlalchemy import text` inside the function `health`, before its `return`.
3. In `app/settings.py`, add `from app import database`.

One of them passes and should not. Find out why in the function `imports`, and repair it. Then answer without running: if a route calls `request.app.state.engine.connect()`, does the test notice? Commit the test and compare with the [answer](../answers/README.md#layers-and-dependencies).

## Summary

Decide who may know whom, keep one direction, and let a test remember it. Use as many layers as you can explain today, and no more.

## Navigation

[Guide](../../../README.md) · [Previous: Naming the Domain](../naming-the-domain/README.md) · [Next: Choosing Between Options](../choosing-between-options/README.md)
