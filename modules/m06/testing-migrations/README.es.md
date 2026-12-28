# Probar migraciones

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Probar una migración con datos ya en las tablas, no solo con la base de datos vacía

## Prerrequisitos

[Probar peticiones simultáneas](../testing-simultaneous-requests/README.es.md), con todo en commits.

## Conceptos

Tus pruebas ejecutan todas las migraciones muchas veces, siempre en tablas vacías. En la tienda es al revés: una migración se ejecuta una vez, y las tablas están llenas. Los errores peligrosos viven en esa diferencia. Un `UPDATE` o un `DELETE` en una tabla vacía no hace nada, y una columna obligatoria nueva entra sin ninguna queja. El historial de Marina es la única copia de lo que ocurrió, y ninguna versión futura recupera una fila perdida.

Así que la prueba hace el mismo recorrido que la tienda:

1. Migra hasta una versión **anterior** y se detiene ahí.
2. Escribe filas con SQL simple. Los modelos describen el hoy, y esas filas son de ayer.
3. Migra hasta la versión más nueva y compara las filas una por una.

Volver atrás pide el mismo cuidado. El hito 0.2 no conoce el motivo `transfer`, así que el `downgrade` de 0003 tiene dos opciones honestas: rechazar o borrar historial. El nuestro rechaza, y un rechazo es un comportamiento que también necesita una prueba.

## Ejemplos

Completa `tests/test_migrations.py`. Los imports y los datos van encima de la prueba que ya tienes:

```python
import pytest
from alembic import command
from sqlalchemy import text

from app.database import build_engine

OLD_DATA = """
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'LED lamp E27');
INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North');
INSERT INTO balances VALUES (1, 1, 25);
INSERT INTO movements (product_id, warehouse_id, change, reason)
VALUES (1, 1, 40, 'purchase'), (1, 1, -12, 'sale'), (1, 1, -3, 'correction');
"""


@pytest.fixture
def scratch(empty_url):
    engine = build_engine(empty_url)
    yield engine
    engine.dispose()
```

Y esto va debajo:

```python
@pytest.mark.parametrize("version", ["0002", "0003"])
def test_the_data_of_an_older_version_survives(alembic, scratch, version):
    command.upgrade(alembic, version)
    with scratch.begin() as connection:
        connection.execute(text(OLD_DATA))
    command.upgrade(alembic, "head")
    with scratch.connect() as connection:
        rows = connection.execute(text("SELECT id, change, reason FROM movements ORDER BY id")).all()
        assert rows == [(1, 40, "purchase"), (2, -12, "sale"), (3, -3, "correction")]
        assert connection.scalar(text("SELECT quantity FROM balances")) == 25
```

Ejecútala y haz el commit. Después copia el archivo terminado, que añade el camino de vuelta, y ejecútalo también:

```bash
python -m pytest -q tests/test_migrations.py
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_migrations.py tests/
python -m pytest -q tests/test_migrations.py
```

## Resultados esperados

Tus pruebas pasan. El archivo terminado también pasa, y aun así el comando termina con un error. Ejecutado en Linux con PostgreSQL 17 en Docker y Python 3.13, abreviado:

```text
3 passed in 0.86s

6 passed in 1.22s
ResourceWarning: <psycopg.Connection object at 0x7f7f7ab5f6b0> was deleted while still open.
```

En la suite completa, el mismo aviso hizo fallar una prueba inocente de `test_service.py`, porque Python limpia la memoria cuando quiere. A ti el error te puede aparecer en otro lugar. La causa es un defecto real, y es nuestro: `migrations/env.py` solo cierra su conexión cuando la migración funciona. Cuando una migración se rechaza, la conexión queda abierta. Ninguna prueba había hecho fallar una migración. Repara la última parte de `migrations/env.py`:

```python
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=Base.metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()  # also when a migration fails, or its connection stays open
```

Ahora las seis pasan, y nada viene después.

## Errores comunes

Cargar las filas antiguas con `app/seed.py`: escribe columnas de hoy, que no existen en 0002. Comparar solo la cantidad de filas: una cantidad alterada conserva el recuento. Probar solo desde la versión anterior: una tienda que se saltó una pasa por dos pasos. Editar una migración antigua para que la prueba pase: las bases de datos que ya la ejecutaron no cambian.

## Seguridad

Es tentador probar con una copia de la base de datos real. Esa copia tiene el historial real y personas reales, y termina en una computadora portátil. Escribe unas pocas filas inventadas que tengan las mismas formas. Y antes de una migración con datos reales, una prueba que pasa no reemplaza una copia de seguridad.

## Actividad guiada

Haz el commit de la reparación. Después planta cada error, predice cuáles de las seis pruebas fallan, ejecuta solo `tests/test_migrations.py` y deshazlo.

1. Una limpieza que nadie pidió. En la migración 0003, como primera línea de `upgrade`. ¿Por qué solo una de las dos versiones lo nota?

```python
    op.execute("DELETE FROM movements WHERE reason = 'correction'")
```

2. Un camino de vuelta "servicial". En el mismo archivo, como primera línea de `downgrade`. ¿Qué diría alguien para defenderlo?

```python
    op.execute("DELETE FROM movements WHERE reason = 'transfer'")
```

3. Un archivo nuevo, `migrations/versions/0005_lab.py`, con una columna obligatoria. Funciona en tablas vacías:

```python
"""lab: a required column"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("products", sa.Column("unit", sa.String(20), nullable=False))


def downgrade() -> None:
    op.drop_column("products", "unit")
```

Borra el archivo al final. Compara con la [respuesta](../answers/README.es.md#probar-migraciones).

## Resumen

Prueba una migración desde una versión antigua con filas dentro, compara las filas y no el recuento, y prueba el rechazo del camino de vuelta. Una migración que falla también es un camino de tu código.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Probar peticiones simultáneas](../testing-simultaneous-requests/README.es.md) · [Siguiente: Evaluar la suite](../judging-the-suite/README.es.md)
