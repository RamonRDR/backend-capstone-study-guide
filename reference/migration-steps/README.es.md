# Pasos de migración

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Cómo cambiar las tablas con Alembic sin perder datos. Cada comando se ejecuta en la carpeta del proyecto.

## alembic revision --autogenerate

Compara los modelos con la base de datos y escribe un borrador de la migración.

**Sintaxis**

```bash
python -m alembic revision --autogenerate --rev-id NUMBER -m "WHAT CHANGES"
```

**Ejemplo**

```python
# python -m alembic revision --autogenerate --rev-id 0005 -m "note of a reservation"
def upgrade() -> None:
    op.add_column('reservations', sa.Column('note', sa.String(length=80), nullable=True))
```

**Cuidado:** Lee el borrador antes de ejecutarlo. Una columna renombrada aparece como una eliminada y otra agregada, lo que borraría los datos.

**Aprende:** [La primera migración](../../modules/m03/first-migration/README.es.md) · [Documentación](https://alembic.sqlalchemy.org/en/latest/autogenerate.html#what-does-autogenerate-detect-and-what-does-it-not-detect)

## alembic upgrade head

Ejecuta, en orden, cada migración que la base de datos todavía no tiene. Ejecútalo una vez, antes de que empiece la nueva versión.

**Sintaxis**

```bash
python -m alembic upgrade head
```

**Ejemplo**

```text
python -m alembic upgrade head
python -m alembic current
0004 (head)
```

**Cuidado:** Mientras se ejecuta, la versión antigua puede seguir activa. Las tablas nuevas también deben servir al código antiguo.

**Aprende:** [Cuándo migrar](../../modules/m07/when-to-migrate/README.es.md) · [Documentación](https://alembic.sqlalchemy.org/en/latest/tutorial.html#running-our-first-migration)

## alembic check

Falla cuando los modelos describen algo que ninguna migración crea. El pipeline lo ejecuta después de `upgrade head`.

**Sintaxis**

```bash
python -m alembic check
```

**Ejemplo**

```text
No new upgrade operations detected.

(with a new column in the models, shortened)
FAILED: New upgrade operations detected: [('add_column', None, 'reservations', Column('note', ...))]
```

**Cuidado:** No lo ve todo. Una condición cambiada en un `CHECK` pasa, así que prueba la regla también con una fila errónea.

**Aprende:** [Probar migraciones](../../modules/m06/testing-migrations/README.es.md) · [Documentación](https://alembic.sqlalchemy.org/en/latest/autogenerate.html#running-alembic-check-to-test-for-new-upgrade-operations)

## alembic current

Dice en qué migración está la base de datos. `history` las lista todas, de la más nueva a la más antigua.

**Sintaxis**

```bash
python -m alembic current
python -m alembic history
```

**Ejemplo**

```text
0004 (head)

0003 -> 0004 (head), users, tokens and who did each change
0002 -> 0003, transfers, reservations and repeated requests
0001 -> 0002, index for the history of a product
<base> -> 0001, first tables
```

**Cuidado:** Una respuesta vacía indica una base de datos sin migraciones o la dirección de otra base. Revisa `STOCKHOUSE_DATABASE_URL`.

**Aprende:** [La primera migración](../../modules/m03/first-migration/README.es.md) · [Documentación](https://alembic.sqlalchemy.org/en/latest/tutorial.html#getting-information)

## alembic downgrade

Deshace migraciones hasta la que indiques. Úsalo en la práctica y en las pruebas. En la tienda, prefiere la imagen anterior o una nueva corrección.

**Sintaxis**

```bash
python -m alembic downgrade REVISION
```

**Ejemplo**

```text
python -m alembic downgrade 0002
(with a transfer already recorded, shortened)
sqlalchemy.exc.IntegrityError: (psycopg.errors.CheckViolation) check constraint "movements_known_reason"
of relation "movements" is violated by some row
```

**Cuidado:** Volver borra las columnas y tablas que agregó la migración, con sus datos. Aquí el comando se detiene y deshace todo, porque la regla antigua no tiene lugar para una transferencia.

**Aprende:** [Volver a una versión anterior](../../modules/m07/going-back/README.es.md) · [Documentación](https://alembic.sqlalchemy.org/en/latest/tutorial.html#downgrading)

## alembic --sql

Muestra el SQL de una migración sin conectarse a la base de datos, para que alguien pueda leerlo antes de ejecutarlo.

**Sintaxis**

```bash
python -m alembic upgrade FROM:TO --sql
python -m alembic downgrade FROM:TO --sql
```

**Ejemplo**

```sql
-- python -m alembic downgrade 0002:0001 --sql, shortened
DROP INDEX movements_by_product;

UPDATE alembic_version SET version_num='0001' WHERE alembic_version.version_num = '0002';
```

**Cuidado:** No sabe en qué migración está tu base de datos. Sin un comienzo, un `upgrade` muestra todo desde la primera migración.

**Aprende:** [Cambiar una tabla en uso](../../modules/m03/changing-a-table-in-use/README.es.md) · [Documentación](https://alembic.sqlalchemy.org/en/latest/offline.html)

## Expand, copy, contract

Renombra o reemplaza una columna mientras dos versiones del servicio usan la tabla. Cada paso acepta la versión anterior.

**Sintaxis**

```text
1. Expand:   add the new column, empty
2. Deploy the version that writes both columns
3. Copy:     fill the old rows, when the first version is gone
4. Deploy the version that uses only the new column
5. Contract: remove the old column, in a later version
```

**Ejemplo**

```python
# products.name becomes products.label, first step
op.add_column("products", sa.Column("label", sa.String(200), nullable=True))
```

**Cuidado:** El último paso cierra el camino de vuelta. Hazlo solo cuando nadie use una versión que necesite la columna antigua.

**Aprende:** [Cambiar una tabla en uso](../../modules/m03/changing-a-table-in-use/README.es.md) · [Documentación](https://alembic.sqlalchemy.org/en/latest/ops.html#alembic.operations.Operations.add_column)

## Named constraint

Da a cada regla de una tabla un nombre que una migración posterior puede eliminar y que un mensaje de error muestra.

**Sintaxis**

```python
op.create_check_constraint(op.f("TABLE_NAME"), "TABLE", "CONDITION")
```

**Ejemplo**

```python
# migrations/versions/0003_transfers_and_reservations.py
REASONS = "movements_known_reason"
op.drop_constraint(op.f(REASONS), "movements", type_="check")
op.create_check_constraint(op.f(REASONS), "movements", "reason IN ('purchase', 'sale', 'correction', 'transfer')")
```

**Cuidado:** Sin `op.f`, la convención de nombres puede agregar otra vez el nombre de la tabla, y la restricción no se encuentra.

**Aprende:** [Reglas en la base de datos](../../modules/m03/rules-in-the-database/README.es.md) · [Documentación](https://alembic.sqlalchemy.org/en/latest/naming.html)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Patrones de base de datos](../database-patterns/README.es.md) · [Siguiente: Transacciones y concurrencia](../transactions-and-concurrency/README.es.md)
