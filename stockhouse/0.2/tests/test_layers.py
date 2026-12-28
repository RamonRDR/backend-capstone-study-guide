"""The rule of docs/decisions/0001: which part of the service may know which library."""
import ast
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1] / "app"
FORBIDDEN = {
    "main.py": {"sqlalchemy", "psycopg", "app.models"},
    "database.py": {"fastapi", "app.main"},
    "models.py": {"fastapi", "app.main", "app.database", "app.settings"},
    "settings.py": {"fastapi", "sqlalchemy", "psycopg", "app.main", "app.database", "app.models"},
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
