# Cambiar una tabla en uso

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Cambiar una tabla en pasos que acepten la versión antigua y la nueva del servicio

## Prerrequisitos

[Índices con evidencia](../indexes-with-evidence/README.es.md), con la migración 0002 aplicada en la primera terminal.

## Conceptos

Imagina que Lumen quiere que la columna `products.name` se llame `label`. Un `RENAME` tarda un instante. Pero la base de datos y el servicio no cambian en el mismo instante: durante unos segundos u horas, la versión antigua trabaja con la tabla nueva. Si la versión nueva falla y vuelves atrás, pasa otra vez.

La salida es tener las dos columnas durante un tiempo, con una versión en medio:

- **Versión A** es la actual. Conoce solo `name`.
- **Versión B** escribe en las dos columnas. Lee `label` y usa `name` cuando `label` está vacía.
- **Versión C** conoce solo `label`.

La tabla cambia en tres pasos, cada uno en una migración:

1. **Expandir:** añade `label`, que puede quedar vacía. La versión A no se entera. Después inicia B en lugar de A.
2. **Mover:** cuando no quede ninguna A activa, copia `name` a `label` donde falte, haz obligatoria `label` y opcional `name`. Después inicia C en lugar de B.
3. **Contraer:** cuando no quede ninguna B activa, elimina `name`.

En cada momento funcionan dos versiones vecinas, así que siempre puedes volver una atrás. El costo es real: tres migraciones y una versión más por un nombre. Si el servicio puede detenerse un minuto, como el de Marina, renombrar con el servicio detenido es una elección honesta.

## Ejemplos

Stockhouse conserva `name`, así que haz esto en una copia. Desde `my-stockhouse`, crea la copia al lado. Esto funciona en Bash y en PowerShell:

```bash
cp -r ../my-stockhouse ../my-stockhouse-next
```

En la copia, la versión B recibe una línea más en `Product`, debajo de `name`:

```python
    label: Mapped[str | None] = mapped_column(String(200))
```

Y una migración, `migrations/versions/0003_product_label.py`:

```python
"""expand: products get a label beside the name"""
import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("products", sa.Column("label", sa.String(200), nullable=True))


def downgrade() -> None:
    op.drop_column("products", "label")
```

En la terminal del lab, todavía en `my-stockhouse`, prepara las tablas, prueba la forma directa y deshazla. El comando largo hace la misma pregunta que `/ready`:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"
python -m alembic upgrade head
python -m app.seed
python tools/sql.py "ALTER TABLE products RENAME COLUMN name TO label"
python -c "from app.database import build_engine, database_state; from app.settings import load_settings; print(database_state(build_engine(load_settings().database_url)))"
python tools/sql.py "ALTER TABLE products RENAME COLUMN label TO name"
```

Ahora expande. Ejecuta el comando largo en las dos carpetas después de la migración y luego añade un producto como lo hace la versión antigua:

```bash
cd ../my-stockhouse-next
python -m alembic upgrade head
# repeat the python -c command here, for version B
cd ../my-stockhouse
# repeat the python -c command here, for version A
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('PLUG-3', 'Plug, 3 pins')"
python tools/sql.py "SELECT sku, name, label FROM products ORDER BY sku"
```

## Resultados esperados

Después de renombrar directamente, la versión A responde `database not migrated`: el servicio dejaría de estar listo. Después del paso de expandir, las dos carpetas responden `ready`, y la versión antigua todavía puede escribir:

```text
sku       name              label
CABLE-10  Cable, 10 metres
LAMP-E27  LED lamp E27
PLUG-3    Plug, 3 pins
SWITCH-1  Single switch
(4 rows)
```

`PLUG-3` muestra por qué la copia de los datos espera a que A se vaya: mientras A está activa, llegan filas nuevas sin `label`. Esto se ejecutó en Linux con PostgreSQL 17 en Docker.

## Errores comunes

Poner los tres pasos en una sola migración: vuelve a ser un rename, solo que más largo. "Can't locate revision identified by '0003'": ejecutaste Alembic en la carpeta antigua, que no tiene ese archivo. Dejar que `--autogenerate` escriba el cambio: ve una columna que se fue y otra que llegó, no un nombre nuevo, y los datos se perderían.

## Seguridad

Casi todo `ALTER TABLE` necesita la tabla para sí solo por un momento. Si una consulta larga la está usando, el cambio espera, y quien llega después espera detrás. `SET lock_timeout = '2s'` antes del cambio hace que desista, y lo intentas más tarde. Eliminar la columna es el paso que `downgrade` no puede deshacer: puede crear `name` otra vez, pero vacía.

## Actividad guiada

1. Completa la tabla con tu predicción: ¿puede cada versión insertar un producto después de cada paso?

| Después de | A inserta | B inserta | C inserta |
|---|---|---|---|
| Expandir | | | |
| Mover | | | |
| Contraer | | | |

2. Escribe el SQL de los pasos de mover y contraer y ejecútalo en el lab. Después de cada uno de los tres pasos, haz el papel de cada versión con estos comandos y corrige tu tabla:

```bash
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('A-1', 'x'); ROLLBACK"
python tools/sql.py "INSERT INTO products (sku, name, label) VALUES ('B-1', 'x', 'x'); ROLLBACK"
python tools/sql.py "INSERT INTO products (sku, label) VALUES ('C-1', 'x'); ROLLBACK"
```

3. Después del paso de mover, ejecuta el comando largo en `my-stockhouse`. ¿Su respuesta coincide con tu tabla? ¿Qué dice eso sobre `/ready`?
4. Limpia y cierra el hito. Borra la carpeta `my-stockhouse-next` y el archivo `many-movements.sql` y comprueba tu proyecto en la primera terminal, con el servicio activo:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE"
python -m pytest -q
python ../backend-capstone-study-guide/practice/check.py 0.2
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.2/migrations migrations
```

Compara con la [respuesta](../answers/README.es.md#cambiar-una-tabla-en-uso). Para otro ejemplo, mira [evolución de los datos](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m05/data-evolution/README.es.md).

## Resumen

Expandir, mover, contraer. Cada paso acepta la versión que se va y la que llega, y no se elimina nada mientras alguien todavía lo usa. Tu Stockhouse está ahora en el hito 0.2.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Índices con evidencia](../indexes-with-evidence/README.es.md)
