# Capas y dependencias

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Decidir qué parte puede conocer a cuál y comprobar esa regla en el código

## Prerrequisitos

[Nombrar el dominio](../naming-the-domain/README.es.md), y `my-stockhouse` con sus diez pruebas pasando.

## Conceptos

Cuando un archivo importa otro, depende de él: un cambio allá puede romper algo aquí. En 0.1 esto es fácil de seguir, porque solo hay cuatro archivos. El servicio va a crecer, y si cualquier archivo puede importar a todos los demás, una columna nueva en la base de datos puede obligarte a editar las rutas.

Una capa es un grupo de código con una responsabilidad y una regla sobre a quién puede conocer. Stockhouse empieza con esta regla:

| Archivo | Responsabilidad | No puede conocer |
|---|---|---|
| `main.py` | Recibir peticiones y responder | SQLAlchemy y Psycopg |
| `database.py` | Hablar con PostgreSQL | FastAPI y `main.py` |
| `settings.py` | Leer el entorno | Todos los demás |

El cuarto archivo, `__init__.py`, solo guarda la versión. Las dependencias van en una dirección: `main.py` conoce a los otros dos, y ninguno lo conoce a él. El costo es que una función sencilla toca dos o tres archivos. Para un script pequeño sería demasiado. Más capas también serían demasiado para este servicio hoy.

Una regla que vive solo en un documento se olvida con la prisa. Esta puede ser una prueba. Para ver más capas en una aplicación mayor, lee [capa de servicio](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m03/service-layer/README.es.md), que es opcional.

## Ejemplos

Crea `tests/test_layers.py`. El módulo `ast` de Python lee un archivo y lista sus imports sin ejecutarlo:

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

Pasa a la primera, porque tu código ya cumple la regla. Una prueba que nunca viste fallar demuestra poco, así que planta una violación. Añade esta línea a los imports de `app/main.py` y ejecuta las pruebas de nuevo:

```python
from sqlalchemy import text
```

## Resultados esperados

La primera ejecución y, después, la que tiene el import plantado, abreviada:

```text
13 passed in 0.19s
```

```text
E       AssertionError: assert ['sqlalchemy'] == []
FAILED tests/test_layers.py::test_a_layer_does_not_know_the_forbidden_ones[main.py]
1 failed, 12 passed in 0.19s
```

El mensaje nombra el archivo y la biblioteca. Las demás pruebas pasan, porque el servicio sigue funcionando: la regla trata del próximo cambio, no de hoy. Esto se ejecutó en Linux con PostgreSQL 17 en Docker. Quita la línea plantada.

## Errores comunes

Crear carpetas vacías llamadas `services` y `repositories` porque un proyecto grande las tiene: una capa sin regla es solo una ruta más larga. Quitar una línea de `FORBIDDEN` para que la prueba pase: eso cambia la decisión, así que necesita un motivo. Olvidar añadir un archivo nuevo a la lista: la prueba no mira los archivos que no conoce.

## Seguridad

Una sola dirección también limita lo que puede filtrarse. Solo `database.py` maneja los errores de PostgreSQL, cuyos textos pueden traer nombres de tablas o del usuario. Si las rutas nunca los ven, no pueden copiarlos en una respuesta por accidente.

## Actividad guiada

Antes de cada ejecución, escribe si la prueba notará el cambio. Prueba uno a la vez y deshazlo.

1. En `app/settings.py`, añade `from app.database import build_engine`.
2. En `app/main.py`, escribe `from sqlalchemy import text` dentro de la función `health`, antes de su `return`.
3. En `app/settings.py`, añade `from app import database`.

Uno de ellos pasa y no debería. Averigua el motivo en la función `imports` y repáralo. Después responde sin ejecutar: si una ruta llama a `request.app.state.engine.connect()`, ¿la prueba lo nota? Haz el commit de la prueba y compara con la [respuesta](../answers/README.es.md#capas-y-dependencias).

## Resumen

Decide quién puede conocer a quién, mantén una sola dirección y deja que una prueba lo recuerde. Usa tantas capas como puedas explicar hoy, y ninguna más.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Nombrar el dominio](../naming-the-domain/README.es.md) · [Siguiente: Elegir entre alternativas](../choosing-between-options/README.es.md)
