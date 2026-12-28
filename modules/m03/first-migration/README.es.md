# La primera migración

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Crear el esquema de PostgreSQL con una migración y comprobarlo con los modelos

## Prerrequisitos

[Saldo e historial](../balance-and-history/README.es.md). Vuelve a tu primera terminal, la que no tiene `lab` en la dirección.

## Conceptos

En el lab creaste las tablas con `create_all` y las tiraste para añadir una regla. Con datos reales no puedes tirarlas. Una migración es un archivo pequeño que lleva la base de datos de un estado al siguiente y también dice cómo volver. Los archivos quedan en orden en el repositorio, así que toda base de datos puede llegar al mismo estado.

Alembic guarda el número de la última migración aplicada en una tabla propia, `alembic_version`, y usa tres archivos:

- `alembic.ini` dice dónde están las migraciones. No tiene dirección ni contraseña.
- `migrations/env.py` se conecta, con la misma variable que el servicio, y muestra los modelos a Alembic.
- `migrations/script.py.mako` es el formulario que rellena cada migración nueva.

Ahora `/ready` también necesita un significado nuevo. En 0.1 preguntaba solo si PostgreSQL responde, y una base de datos sin tablas también responde. En 0.2 el servicio pregunta por cada tabla y columna que usa, sin leer ninguna fila. No compara el número de la migración: una base de datos más nueva que todavía lo tiene todo sería rechazada sin motivo. La migración se ejecuta como un paso separado, nunca dentro del arranque del servicio.

## Ejemplos

Trae los tres archivos, léelos y deja que Alembic compare los modelos con la base de datos vacía:

```bash
mkdir migrations
mkdir migrations/versions
cp ../backend-capstone-study-guide/stockhouse/0.2/alembic.ini alembic.ini
cp ../backend-capstone-study-guide/stockhouse/0.2/migrations/env.py migrations/env.py
cp ../backend-capstone-study-guide/stockhouse/0.2/migrations/script.py.mako migrations/script.py.mako
python -m alembic revision --autogenerate --rev-id 0001 -m "first tables"
```

Lee el nuevo `migrations/versions/0001_first_tables.py`: es un borrador, y tú respondes por él. Compáralo con el del hito, que crea las mismas tablas en un formato más ordenado, y quédate con el del hito:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.2/migrations/versions/0001_first_tables.py migrations/versions/0001_first_tables.py
```

Antes de aplicarla, repara `/ready`. En `app/database.py`, importa `select` en lugar de `text`, `ProgrammingError` junto a `SQLAlchemyError` y `Base` de `app.models`. Después reemplaza `is_ready`:

```python
READY = "ready"


def database_state(engine: Engine) -> str:
    """Say whether this version of the service can work with the database as it is now.

    It asks for the tables and columns that this version uses, not for an exact migration.
    A newer database that still has them is fine.
    """
    try:
        with engine.connect() as connection:
            for table in Base.metadata.sorted_tables:
                connection.execute(select(table).limit(0))
    except ProgrammingError:
        return "database not migrated"
    except SQLAlchemyError:
        return "database unavailable"
    return READY
```

En `app/main.py`, importa `READY` y `database_state` en lugar de `is_ready` y cambia el cuerpo de `ready`. En `app/__init__.py`, cambia la versión a `0.2.0`:

```python
        state = database_state(request.app.state.engine)
        if state != READY:
            response.status_code = 503
        return {"status": state}
```

Inicia el servicio con `python -m uvicorn app.main:create_app --factory` en otra terminal con el entorno y la misma dirección. Compruébalo con la base de datos vacía, migra y comprueba otra vez. El servicio sigue encendido todo el tiempo:

```bash
python ../backend-capstone-study-guide/practice/check.py 0.2 --database-empty
python -m alembic upgrade head
python -m alembic check
python ../backend-capstone-study-guide/practice/check.py 0.2
```

## Resultados esperados

Ejecutado en Linux con PostgreSQL 17 en Docker:

```text
Milestone 0.2, database empty: 0 problem(s).
No new upgrade operations detected.
Milestone 0.2, database running: 0 problem(s).
```

`python -m alembic downgrade base` quita las cuatro tablas, y `/ready` vuelve a responder `database not migrated`. Subir otra vez las trae de vuelta, vacías.

`alembic check` compara tablas, columnas, tipos, índices y claves foráneas. Con esta configuración, no compara restricciones `CHECK` ni valores por defecto. Su "no new operations" no es una promesa de que ambos sean iguales.

## Errores comunes

"Target database is not up to date": ejecuta `upgrade head` antes de `check` o de un nuevo `--autogenerate`. "No module named 'app'": no estás en la carpeta `my-stockhouse`. Editar una migración que otra base de datos ya aplicó: Alembic ve el mismo número y no hace nada allí. Escribe una nueva.

## Seguridad

`downgrade base` borra las tablas con todo lo que contienen. Hoy es inofensivo, porque están vacías. Con datos, `downgrade` no es un deshacer: las filas no vuelven.

## Actividad guiada

En la terminal del lab, ejecuta `python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"` y `python -m alembic upgrade head`. Escribe cada predicción antes de ejecutar.

1. Añade `barcode: Mapped[str] = mapped_column(String(40))` a `Product` y no escribas ninguna migración. ¿Qué dirá `alembic check`? ¿Qué diría `/ready`? Deshaz el cambio.
2. Borra de la migración la línea con `balances_never_negative`, ejecuta `downgrade base` y `upgrade head` y después `alembic check`. ¿Qué dice? Encuentra una forma de ver la diferencia que no ve.
3. Pon la línea de vuelta, baja y sube otra vez. Después escribe `docs/decisions/0003-ready-means-the-tables-are-there.md` con tus palabras, con las opciones que rechazaste, y añádela a la lista en `docs/decisions/README.md`.

Compara con la [respuesta](../answers/README.es.md#la-primera-migración). Para saber más de la herramienta, mira [migraciones con Alembic](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m05/alembic-migrations/README.es.md).

## Resumen

La migración crea las tablas, los modelos las describen, y `check` compara la mayor parte de ambos. Lee lo que se generó y deja que `/ready` diga si esta versión puede trabajar.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Saldo e historial](../balance-and-history/README.es.md) · [Siguiente: Datos iniciales](../seed-data/README.es.md)
