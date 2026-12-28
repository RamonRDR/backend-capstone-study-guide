# Del dominio a las tablas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Convertir productos, almacenes y movimientos en tablas con claves claras

## Prerrequisitos

[Revisar el diseño](../../m02/reviewing-the-design/README.es.md), con los nombres de tu dominio escritos en `docs/domain.md`.

## Conceptos

Ya tienes los nombres: producto, almacén, saldo y movimiento. Ahora cada uno se convierte en una tabla. La pregunta que decide casi todo el diseño no es "¿qué columnas?", sino "¿qué hace que una fila sea distinta de todas las demás?". La respuesta es la clave.

| Tabla | Una fila es | Clave |
|---|---|---|
| `products` | Un tipo de cosa que Lumen vende | `id`, y `sku` también es único |
| `warehouses` | Un lugar con su propio conteo | `id`, y `code` también es único |
| `balances` | Un producto en un almacén, ahora | El par `product_id` y `warehouse_id` |
| `movements` | Un cambio de un saldo | `id` |

¿Por qué un producto necesita un `id` si el `sku` nunca se repite? El `sku` lo eligen personas, y lo que eligen las personas puede escribirse mal. Las otras tablas guardan el `id`, que no significa nada y nunca necesita una corrección. El costo es una columna más y un join más. La API mostrará solo el `sku`.

La clave de `balances` es el par, porque el mismo producto no puede tener dos saldos en el mismo lugar. Con los movimientos pasa lo contrario: el mismo producto puede venderse dos veces en el mismo almacén, incluso en el mismo segundo. Nada en la fila sirve de clave, y por eso recibe un `id`.

## Ejemplos

Crea `app/models.py` en `my-stockhouse`. Este archivo describe las tablas para el código. No las crea:

```python
"""The tables of Stockhouse. The migrations create them; this file only describes them to the code."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Identity, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    sku: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(200))


class Warehouse(Base):
    __tablename__ = "warehouses"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(200))


class Balance(Base):
    """How many units of one product are in one warehouse now."""
    __tablename__ = "balances"

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), primary_key=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), primary_key=True)
    quantity: Mapped[int]


class Movement(Base):
    """One change of a balance. A row is never edited or deleted: a mistake gets a correction."""
    __tablename__ = "movements"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"))
    change: Mapped[int]
    reason: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
```

El archivo nuevo también es una capa nueva. En `tests/test_layers.py`, añade su línea en `FORBIDDEN` y prohíbe `app.models` en `settings.py`, si todavía no lo hiciste:

```python
    "models.py": {"fastapi", "app.main", "app.database", "app.settings"},
```

Después, pregunta a SQLAlchemy qué SQL representa la descripción. Solo muestra el texto y no toca ninguna base de datos:

```bash
python -c "from sqlalchemy.dialects import postgresql; from sqlalchemy.schema import CreateTable; from app.models import Base; [print(CreateTable(table).compile(dialect=postgresql.dialect())) for table in Base.metadata.sorted_tables]"
python -m pytest -q
```

## Resultados esperados

Cuatro tablas, en un orden en que cada una viene después de las que necesita. Esta es la parte de `balances`, abreviada:

```text
CREATE TABLE balances (
	product_id INTEGER NOT NULL, 
	warehouse_id INTEGER NOT NULL, 
	quantity INTEGER NOT NULL, 
	PRIMARY KEY (product_id, warehouse_id), 
	FOREIGN KEY(product_id) REFERENCES products (id), 
	FOREIGN KEY(warehouse_id) REFERENCES warehouses (id)
)
```

Cada columna tiene `NOT NULL`, porque el tipo es `Mapped[int]` y no `Mapped[int | None]`. Las pruebas terminan con `14 passed`, una más que antes: la capa nueva. Tu número puede ser otro si escribiste más pruebas. Esto se ejecutó en Linux con Python 3.13.

## Errores comunes

Una columna para cada almacén, como `north` y `south`: Marina dijo que puede abrir un tercero, y entonces cambian la tabla y todas las consultas. Una columna `warehouse` dentro de `products`: un producto está en dos lugares a la vez. Una fecha sin zona horaria: dos computadoras pueden leer dos momentos distintos.

## Seguridad

Guarda solo lo que responde a un requisito. Sería fácil añadir el nombre del cliente al movimiento, pero nadie lo pidió. Un dato que no guardas no se puede filtrar.

## Actividad guiada

Decide cada caso y escribe una frase con el motivo:

1. Abre un tercer almacén, el Este. ¿Qué cambia en las tablas?
2. Alguien escribió `LAMP-E72` en lugar de `LAMP-E27`, y el producto ya tiene 300 movimientos. ¿Cuántas filas hay que corregir en tu diseño? ¿Y si `sku` fuera la clave que guarda `movements`?
3. Una persona del equipo le da a `balances` un `id` propio como clave primaria y no cambia nada más. ¿Qué dato incorrecto se vuelve posible?
4. Otra persona quiere el par `product_id` y `created_at` como clave de `movements`. ¿Qué sale mal?

Compara con la [respuesta](../answers/README.es.md#del-dominio-a-las-tablas). Para practicar más, mira [de los requisitos a las entidades](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m08/requirements-to-entities/README.es.md).

## Resumen

Di qué es una fila, y la clave aparece. Dale un `id` a lo que nombran las personas y mantén el nombre único. Usa el par cuando es el par lo que no puede repetirse.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Reglas en la base de datos](../rules-in-the-database/README.es.md)
