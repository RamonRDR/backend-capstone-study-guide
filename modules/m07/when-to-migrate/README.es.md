# Cuándo migrar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Ejecutar las migraciones una vez, antes de la versión nueva, aunque varias copias inicien a la vez

## Prerrequisitos

[Configuración por entorno](../configuration-per-environment/README.es.md), con todo en commits, la base de datos activa y las dos variables definidas en la terminal. El experimento y la prueba solo necesitan Python. En el punto 2 de la actividad hay una forma sin Docker.

## Conceptos

M03 decidió **cómo** cambiar una tabla en uso. Ahora decide **quién** ejecuta la migración y en qué momento. Hay tres respuestas comunes:

| Quién | Bueno | Malo |
|---|---|---|
| Una persona, a mano | Simple | Un día se olvida |
| El servicio, cuando inicia | Nunca se olvida | Cada copia lo intenta, y el servicio necesita permiso para cambiar tablas toda su vida |
| Un paso de la entrega, antes del servicio | Se ejecuta una vez, y un fallo detiene la entrega | Un paso más que mantener |

Stockhouse usa la tercera: es el servicio `migrate` de `compose.yaml`. Pero "una vez" es un deseo. Dos personas pueden entregar al mismo tiempo, o dos máquinas pueden iniciar juntas. Alembic lee la versión actual, decide qué falta y lo ejecuta. Si dos copias leen antes de que una escriba, las dos deciden lo mismo. Son otra vez los dos vendedores de Marina, con tablas en lugar de lámparas.

La cura también es la misma, un bloqueo. Todavía no hay una fila que bloquear, así que PostgreSQL ofrece un [advisory lock](https://www.postgresql.org/docs/17/explicit-locking.html): un bloqueo sobre un número que tú eliges. Se libera al final de la transacción. PostgreSQL no obliga a nadie a pedirlo, así que solo protege a quien usa `migrations/env.py`.

## Ejemplos

Mira primero el problema. Guarda esto como `together.py`. Trabaja en un esquema `lab`, que crea y borra:

```python
"""Four copies of a new version start together, in an empty schema. How many can migrate?"""
import os
import subprocess
import sys

import psycopg

from app.settings import load_settings

url = load_settings().database_url
migrate = [sys.executable, "-m", "alembic", "upgrade", "head"]
environment = dict(os.environ, STOCKHOUSE_DATABASE_URL=url + "?options=-csearch_path%3Dlab")
reasons = set()
with psycopg.connect(url.replace("+psycopg", ""), autocommit=True) as connection:
    for attempt in range(1, 6):
        connection.execute("DROP SCHEMA IF EXISTS lab CASCADE")
        connection.execute("CREATE SCHEMA lab")
        copies = [subprocess.Popen(migrate, env=environment, stderr=subprocess.PIPE, text=True) for _ in range(4)]
        errors = [copy.communicate()[1] for copy in copies]
        print("attempt", attempt, "worked:", sum(copy.returncode == 0 for copy in copies), "of 4")
        reasons.update(line for error in errors for line in error.splitlines() if line.startswith("psycopg.errors"))
    connection.execute("DROP SCHEMA lab CASCADE")
print("\n".join(sorted(reasons)))
```

Ejecútalo con `python together.py`. Después, en `migrations/env.py`, escribe el bloqueo entre `begin_transaction` y `run_migrations` y ejecútalo otra vez:

```python
            with context.begin_transaction():
                # One at a time in each schema: whoever comes second waits here, and then finds nothing left to do.
                context.execute("SELECT pg_advisory_xact_lock(hashtext('stockhouse ' || current_schema()))")
                context.run_migrations()
```

## Resultados esperados

Antes y después, en Linux con PostgreSQL 17 en Docker. Los primeros números cambian en cada ejecución:

```text
attempt 1 worked: 3 of 4
attempt 2 worked: 1 of 4
attempt 3 worked: 2 of 4
attempt 4 worked: 2 of 4
attempt 5 worked: 1 of 4
psycopg.errors.UniqueViolation: duplicate key value violates unique constraint "pg_type_typname_nsp_index"

attempt 1 worked: 4 of 4
attempt 2 worked: 4 of 4
attempt 3 worked: 4 of 4
attempt 4 worked: 4 of 4
attempt 5 worked: 4 of 4
```

Sin el bloqueo, nada se dañó aquí: PostgreSQL rechazó la segunda tabla con el mismo nombre. Pero una copia que falló es una entrega que se detiene, con un mensaje que nadie entiende. Una migración que cambia filas quizá no se rechazaría.

## Errores comunes

Pedir el bloqueo después de `run_migrations` o en otra transacción: no protege nada. Confiar en el bloqueo para SQL escrito a mano. Migrar en `create_app`: con cuatro procesos, cuatro migraciones. Leer "hoy no falló nada" como prueba: con dos copias, el problema solo es más raro.

## Seguridad

`together.py` borra el esquema `lab` de la base de datos de tu dirección. Úsalo solo con la base de datos de práctica. En la tienda, haz la copia de los datos **antes** de la migración: ningún bloqueo recupera una fila.

## Actividad guiada

1. Borra `together.py`, cuyo resultado depende de la suerte. Copia la prueba que no depende de ella y ejecútala. Después quita la línea del bloqueo, predice el mensaje y cuánto espera la prueba, ejecútala y vuelve a poner la línea:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/tests/test_migrations.py tests/
python -m pytest -q tests/test_migrations.py
```

2. Haz el commit. Ahora una migración que los datos reales rechazan. Crea `migrations/versions/0005_lab.py`:

```python
"""lab: short names only"""
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(op.f("products_short_name"), "products", "char_length(name) <= 12")


def downgrade() -> None:
    op.drop_constraint(op.f("products_short_name"), "products", type_="check")
```

Con el servicio de `compose.yaml` activo, entrega de dos formas y, después de cada una, pregunta `curl http://127.0.0.1:8000/ready`. La forma A construye y migra primero. La forma B es el comando de siempre. ¿En cuál puede Marina seguir vendiendo?

```bash
# Way A
docker compose build
docker compose run --rm migrate
# Way B
docker compose up --build --detach --wait
```

Sin Docker, la forma A es `python -m alembic upgrade head` en una terminal mientras `uvicorn` está activo en otra. La forma B es detener `uvicorn`, migrar e iniciarlo solo si la migración sale bien.

3. Borra el archivo e inicia el servicio otra vez. Después escribe la decisión 0008: quién migra, las opciones que rechazaste y qué orden usarías en la tienda. ¿Qué debe ser verdad sobre las tablas nuevas para que la forma A sea posible?

Compara con la [respuesta](../answers/README.es.md#cuándo-migrar).

## Resumen

Migra en un paso de la entrega, antes de la versión nueva, y detén la entrega cuando falle. Un bloqueo convierte "una vez" de deseo en hecho, para todos los que usan la misma puerta.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Configuración por entorno](../configuration-per-environment/README.es.md) · [Siguiente: El pipeline del proyecto](../the-project-pipeline/README.es.md)
