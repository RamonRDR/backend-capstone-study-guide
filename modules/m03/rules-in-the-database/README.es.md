# Reglas en la base de datos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Elegir qué reglas debe rechazar la base de datos aunque el código las olvide

## Prerrequisitos

[Del dominio a las tablas](../from-domain-to-tables/README.es.md), con PostgreSQL en funcionamiento y `app/models.py` en su lugar.

## Conceptos

Tu código comprobará que una retirada cabe en el saldo. Pero los datos tienen otras puertas: un script que alguien ejecuta una vez, un segundo servicio, un defecto en tu próxima versión. Una regla que vive solo en el código protege una puerta. Una regla en la tabla, llamada restricción, las protege todas.

| Restricción | Qué rechaza aquí |
|---|---|
| `NOT NULL` | Un producto sin nombre |
| `UNIQUE` | Dos productos con el mismo `sku` |
| `FOREIGN KEY` | Un saldo en un almacén que no existe |
| `CHECK` | Un saldo por debajo de cero o un motivo que nadie conoce |

Estas reglas miran una fila o una clave. "El saldo es la suma de su historial" mira muchas filas de dos tablas, y "solo un gerente corrige" necesita saber quién lo pide. Reglas así se quedan en el código, con pruebas.

La base de datos no reemplaza la comprobación del código. Rechaza tarde y con un texto técnico, mientras que el código puede decir cuántas unidades quedan. Una restricción también tiene un costo: cambiarla después es cambiar una tabla. Pon ahí solo lo que nunca puede ser falso.

## Ejemplos

Trae la herramienta pequeña del hito, que ejecuta SQL sin `psql`:

```bash
cp -r ../backend-capstone-study-guide/stockhouse/0.2/tools tools
python tools/sql.py "CREATE SCHEMA lab"
```

Un esquema es un espacio separado para tablas dentro de la misma base de datos. `lab` es tuyo para romperlo. Abre una segunda terminal en la misma carpeta, con el entorno activo y la dirección definida, y añade el esquema a la dirección, una sola vez. En Bash:

```bash
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dlab"
```

En PowerShell:

```powershell
$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dlab"
```

Esta guía la llama la terminal del lab. En ella, crea las tablas a partir de los modelos e intenta romperlas:

```bash
python -c "from app.database import build_engine; from app.models import Base; from app.settings import load_settings; Base.metadata.create_all(build_engine(load_settings().database_url))"
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('lamp e27', 'LED lamp E27'); INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North')"
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 1, -5)"
```

PostgreSQL lo acepta todo, incluso menos cinco lámparas. Ahora añade las reglas a `app/models.py`. Importa `CheckConstraint` y `MetaData` de `sqlalchemy` y cambia estas partes:

```python
class Base(DeclarativeBase):
    # Every constraint gets a name that a later migration and an error message can use.
    metadata = MetaData(naming_convention={
        "pk": "%(table_name)s_pk",
        "uq": "%(table_name)s_%(column_0_name)s_unique",
        "fk": "%(table_name)s_%(column_0_name)s_fk",
        "ck": "%(table_name)s_%(constraint_name)s",
    })

# In Product, below __tablename__:
    __table_args__ = (CheckConstraint("sku ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name="sku_format"),)

# In Balance:
    __table_args__ = (CheckConstraint("quantity >= 0", name="never_negative"),)

# In Movement:
    __table_args__ = (
        CheckConstraint("change <> 0", name="change_something"),
        CheckConstraint("reason IN ('purchase', 'sale', 'correction')", name="known_reason"),
    )
```

En la terminal del lab, empieza de nuevo el esquema, repite el comando largo `python -c` de arriba e inserta datos correctos, seguidos de datos incorrectos:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"
# repeat the python -c command here
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'LED lamp E27'); INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North')"
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 1, -5)"
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'Again')"
python tools/sql.py "INSERT INTO products (sku) VALUES ('CABLE-10')"
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 99, 5)"
```

## Resultados esperados

Las dos filas correctas entran, y cada fila incorrecta es rechazada por su propia regla. Ejecutado en Linux con PostgreSQL 17 en Docker:

```text
error: new row for relation "balances" violates check constraint "balances_never_negative"
DETAIL:  Failing row contains (1, 1, -5).
error: duplicate key value violates unique constraint "products_sku_unique"
DETAIL:  Key (sku)=(LAMP-E27) already exists.
error: null value in column "name" of relation "products" violates not-null constraint
DETAIL:  Failing row contains (4, CABLE-10, null).
error: insert or update on table "balances" violates foreign key constraint "balances_warehouse_id_fk"
DETAIL:  Key (warehouse_id)=(99) is not present in table "warehouses".
```

El nombre de la restricción es la parte útil. Un programa reconoce `products_sku_unique`, y una migración puede quitarla. El número 4 del tercer mensaje puede ser otro para ti: una fila rechazada también gasta un `id`, así que los huecos en la numeración son normales.

## Errores comunes

"relation does not exist": estás en la terminal sin `lab` o te saltaste el comando `python -c`. Añadir una regla a los modelos y esperar que la tabla cambie: `create_all` crea solo lo que falta y nunca cambia una tabla que existe. Leer el texto del error en el código: cambia con el idioma del servidor, y el nombre no.

## Seguridad

`DROP SCHEMA lab CASCADE` borra el esquema `lab` con todo lo que contiene, y nada fuera de él. Lee el nombre antes de pulsar Enter. La línea `DETAIL` muestra datos de la fila, así que este texto de error nunca debe llegar a un cliente de la API.

## Actividad guiada

1. En la terminal del lab, predice cuáles de estos cuatro rechaza la base de datos y por qué restricción. Después ejecútalos.

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 0, 'correction')"
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 5, 'gift')"
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('CABLE-10', '')"
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -5, 'purchase')"
```

2. Para cada uno que fue aceptado, decide: ¿añadir una restricción, dejarlo al código o preguntarle a Marina?
3. ¿Dónde va cada regla, en la base de datos o en el código? "Una retirada se lleva como máximo lo disponible", "una transferencia cambia los dos lados o ninguno", "el código de un almacén nunca se repite".

Compara con la [respuesta](../answers/README.es.md#reglas-en-la-base-de-datos) y deja el esquema `lab` como está para la próxima lección.

## Resumen

Pon en la tabla las reglas que nunca pueden ser falsas y que una fila o una clave puede responder. Dale un nombre a cada una. El resto es del código.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Del dominio a las tablas](../from-domain-to-tables/README.es.md) · [Siguiente: Saldo e historial](../balance-and-history/README.es.md)
