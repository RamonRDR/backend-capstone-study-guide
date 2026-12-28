# Probar con PostgreSQL

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Dar a cada prueba un estado limpio en un PostgreSQL real sin recrear la base de datos

## Prerrequisitos

[Probar las reglas](../testing-the-rules/README.es.md), con `tests/test_lab.py` borrado y todo en commits.

## Conceptos

Toda prueba necesita saber qué hay en las tablas cuando empieza. Hasta ahora, cada una recibía un esquema nuevo, ejecutaba todas las migraciones y lo borraba al final. Eso es muy seguro y lento, y cada migración nueva hace más lentas todas las pruebas. Cuando una suite es lenta, la gente la ejecuta menos.

Hay otros tres caminos:

| Camino | Por qué sirve o no |
|---|---|
| Ejecutar cada prueba en una transacción y deshacerla | El más rápido. Pero el servicio abre sus propias transacciones, y dos peticiones simultáneas solo ven datos confirmados con commit |
| SQLite en memoria | Sin servidor. Pero los bloqueos y parte del SQL serían otros, y son justo lo que hay que demostrar |
| Migrar una vez y vaciar las tablas antes de cada prueba | El mismo PostgreSQL y commits reales. Alguien debe recordar todas las tablas |

El último sirve. La limpieza ocurre **antes** de la prueba, no después. Cada prueba prepara su propio terreno y no confía en que la anterior lo dejó en orden.

## Ejemplos

Copia el `conftest.py` terminado y el `test_database.py` sin las dos pruebas de migraciones:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/conftest.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_database.py tests/
```

Estas son las dos partes que importan. `scope="session"` ejecuta la primera una sola vez en toda la ejecución:

```python
@pytest.fixture(scope="session")
def url() -> Iterator[str]:
    """The tables, created by the migrations only once."""
    with new_schema(SCHEMA) as url, pytest.MonkeyPatch.context() as patch:
        patch.setenv(DATABASE_URL, url)
        command.upgrade(Config(CONFIG), "head")
        yield url


@pytest.fixture
def engine(shared_engine: Engine) -> Engine:
    names = ", ".join(table.name for table in Base.metadata.sorted_tables)
    with shared_engine.begin() as connection:
        connection.execute(text(f"TRUNCATE {names} RESTART IDENTITY"))
    return shared_engine
```

Dos pruebas usaban los nombres antiguos. En `tests/test_access.py`, el último argumento de `test_the_command_adds_and_disables` cambia de `alembic` a `url`. En `tests/test_limits.py`, la prueba de un defecto del servicio recibe `(shop, url, monkeypatch)` y usa `Settings(url)`.

Las migraciones son la excepción: necesitan un esquema sin tablas. Crea `tests/test_migrations.py`. La otra prueba antigua, la de bajar y subir otra vez, vuelve ahí en [Probar migraciones](../testing-migrations/README.es.md):

```python
"""The migrations with data already in the tables, which is how they run in the shop."""
from alembic import command


def test_the_migrations_and_the_models_agree(alembic):
    command.upgrade(alembic, "head")
    command.check(alembic)
```

## Resultados esperados

Antes y después, en la misma máquina, con Linux y PostgreSQL 17 en Docker:

```text
151 passed in 28.28s
150 passed in 12.63s
```

En varias ejecuciones, la suite antigua tardó de 25 a 28 s y la nueva, de 12 a 14 s. En dos pruebas vecinas se ve el motivo. La primera paga las migraciones, y la segunda, solo la limpieza y los datos de ejemplo:

```text
0.23s setup    tests/test_stock.py::test_the_last_unit_can_be_sold
0.03s setup    tests/test_stock.py::test_a_refused_sale_changes_nothing
```

## Errores comunes

Escribir los nombres de las tablas a mano: la próxima tabla se olvida, por eso la lista viene de los modelos. Una prueba que necesita las filas de la anterior: pasa en la ejecución completa y falla sola. `TRUNCATE` con una petición todavía abierta: necesita las tablas para sí solo y espera, así que una prueba que deja una conexión abierta puede detener la suite.

## Seguridad

`TRUNCATE` borra todas las filas de las tablas que nombra, sin preguntar. Aquí es seguro solo porque la dirección lleva el esquema `stockhouse_tests`. Nunca escribas una fixture así con la dirección simple de una base de datos: un día la variable apuntará a datos reales.

## Actividad guiada

Rompe la fixture nueva y predice cada resultado antes de ejecutar. Deshaz cada cambio.

1. Una tabla que nadie limpia: añade `if table.name != "request_keys"` dentro del `join`, después de `sorted_tables`. Ejecuta la suite completa. Después ejecuta solo `python -m pytest -q -k key_belongs`.
2. Lo mismo con `"movements"`.
3. Quita `RESTART IDENTITY`. ¿Qué dice el resultado sobre tus pruebas?
4. Ejecuta la suite en dos terminales al mismo tiempo. Después dale a una de ellas un esquema propio, con una de las líneas de abajo, y repite. La primera línea es para Bash, y la segunda, para PowerShell. Cierra esa terminal al final.

```bash
export STOCKHOUSE_TEST_SCHEMA=stockhouse_second
```

```powershell
$env:STOCKHOUSE_TEST_SCHEMA = "stockhouse_second"
```

5. Escribe `docs/decisions/0007-one-database-for-the-suite.md` con las opciones, el motivo y el precio, y añádelo a la lista.

Compara con la [respuesta](../answers/README.es.md#probar-con-postgresql). El mismo tema con SQLite está en [probar con una base de datos aislada](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m07/database-tests/README.es.md).

## Resumen

Prepara la parte cara una vez y limpia la parte barata antes de cada prueba. Conserva el PostgreSQL real, toma la lista de tablas de los modelos y da a cada ejecución un esquema propio.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Probar las reglas](../testing-the-rules/README.es.md) · [Siguiente: Probar el contrato](../testing-the-contract/README.es.md)
