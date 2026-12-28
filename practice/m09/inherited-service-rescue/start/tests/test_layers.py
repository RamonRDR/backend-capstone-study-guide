# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
"""The rule of docs/decisions/0001: which part of the service may know which library."""
import ast
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1] / "app"
WEB = {"fastapi", "starlette", "pydantic", "app.main", "app.routes", "app.errors", "app.schemas", "app.limits"}
DATABASE = {"sqlalchemy", "psycopg", "app.models"}
FORBIDDEN = {
    "main.py": DATABASE,
    "routes.py": DATABASE,
    "errors.py": DATABASE,
    "schemas.py": DATABASE | {"app.database", "app.stock", "app.catalog"},
    "logs.py": DATABASE | {"app.database", "app.stock", "app.catalog", "app.access"},
    "limits.py": DATABASE | {"app.database", "app.stock", "app.catalog"},
    "access.py": WEB,
    "users.py": WEB,
    "rules.py": WEB | DATABASE | {"app"},
    "stock.py": WEB,
    "catalog.py": WEB,
    "seed.py": WEB,
    "returns.py": WEB,
    "people.py": WEB,
    "database.py": WEB,
    "models.py": WEB | {"app.database", "app.settings"},
    "settings.py": WEB | DATABASE | {"app.database"},
}


def imports(path: Path) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            found.add(node.module)
            found.update(f"{node.module}.{alias.name}" for alias in node.names)
    return found


@pytest.mark.parametrize("name", FORBIDDEN)
def test_a_layer_does_not_know_the_forbidden_ones(name):
    wrong = [module for module in imports(APP / name) for banned in FORBIDDEN[name]
             if module == banned or module.startswith(banned + ".")]
    assert wrong == []


def test_every_file_has_a_rule():
    assert {path.name for path in APP.glob("*.py")} - {"__init__.py"} == set(FORBIDDEN)
