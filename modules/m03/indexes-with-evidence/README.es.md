# Índices con evidencia

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Crear un índice solo después de un plan medido y decir cuánto cuesta

## Prerrequisitos

[Consultas para preguntas reales](../queries-for-real-questions/README.es.md).

## Conceptos

Para encontrar los movimientos de un producto, PostgreSQL lee la tabla entera y descarta el resto. Un índice es una segunda copia, ordenada, de algunas columnas, que dice dónde está cada fila. Evita esa lectura, y no es gratis: ocupa espacio, y cada movimiento nuevo también debe escribirse en él.

Así que un índice es una compra, y una compra necesita un motivo. Pregunta tres cosas: qué pregunta del servicio es lenta, qué dice el plan antes y después, y cuánto pagamos. El historial de un producto es un buen candidato, porque `GET /products/{sku}/movements` está en el contrato y `movements` solo crece.

Siete filas no demuestran nada. Necesitas muchas filas inventadas, en el lab. `EXPLAIN (ANALYZE, BUFFERS)` ejecuta la consulta y muestra el plan. Mira primero `Buffers`, el número de bloques de 8 kB que tocó, y `Rows Removed by Filter`, el trabajo descartado. El tiempo cambia con la máquina y en cada ejecución, y los bloques casi no cambian.

## Ejemplos

Guarda esto como `many-movements.sql` en `my-stockhouse`. Sirve solo para la medición, así que no hagas commit de él:

```sql
-- Invented data for a measurement. Run it only in the schema lab.
INSERT INTO products (sku, name)
SELECT 'TEST-' || n, 'Test product ' || n FROM generate_series(1, 1000) AS n;

INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North'), ('SOUTH', 'South');

INSERT INTO movements (product_id, warehouse_id, change, reason, created_at)
SELECT 1 + n % 1000, 1 + n % 2, 1 + n % 9, 'purchase', '2026-01-01T00:00:00Z'::timestamptz + n * interval '1 minute'
FROM generate_series(1, 200000) AS n;

ANALYZE;
```

En la terminal del lab, cárgalo en tablas vacías y mide. La carga tardó 7 segundos aquí:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"
python -m alembic upgrade head
python tools/sql.py many-movements.sql
python tools/sql.py "EXPLAIN (ANALYZE, BUFFERS) SELECT id, change, reason FROM movements WHERE product_id = 500 ORDER BY id"
python tools/sql.py "SELECT pg_size_pretty(pg_table_size('movements')) AS data, pg_size_pretty(pg_indexes_size('movements')) AS indexes"
```

La evidencia está ahí, así que describe el índice en el modelo. Importa `Index` de `sqlalchemy` y añade esta línea a `__table_args__` de `Movement`. El `id` va en segundo lugar porque el historial se lee en ese orden:

```python
        Index("movements_by_product", "product_id", "id"),
```

Escribe la migración a mano, en `migrations/versions/0002_movements_by_product.py`:

```python
"""index for the history of a product"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("movements_by_product", "movements", ["product_id", "id"])


def downgrade() -> None:
    op.drop_index("movements_by_product", table_name="movements")
```

Ejecuta `python -m alembic upgrade head` y `python -m alembic check` en el lab y repite las dos mediciones. Para el costo de escritura, inserta 100000 filas con el índice y sin él. El `ROLLBACK` del final deshace las filas y también el `DROP INDEX`:

```bash
python tools/sql.py "EXPLAIN (ANALYZE) INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT 1 + n % 1000, 1, 1, 'purchase' FROM generate_series(1, 100000) AS n; ROLLBACK"
python tools/sql.py "DROP INDEX movements_by_product; EXPLAIN (ANALYZE) INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT 1 + n % 1000, 1, 1, 'purchase' FROM generate_series(1, 100000) AS n; ROLLBACK"
```

## Resultados esperados

Las líneas importantes del plan antes, abreviado:

```text
Gather Merge  (... rows=200 loops=1)
  Buffers: shared hit=1704
  ->  Sort
        ->  Parallel Seq Scan on movements
              Filter: (product_id = 500)
              Rows Removed by Filter: 99900
Execution Time: 10.036 ms
```

Y después:

```text
Sort  (... rows=200 loops=1)
  Buffers: shared hit=207
  ->  Bitmap Heap Scan on movements
        Heap Blocks: exact=200
        ->  Bitmap Index Scan on movements_by_product
              Index Cond: (product_id = 500)
Execution Time: 1.160 ms
```

| Medido aquí | Antes | Después |
|---|---:|---:|
| Bloques tocados por la consulta | 1704 | 207 |
| Tamaño de todos los índices de la tabla | 4408 kB | 8816 kB |
| Insertar 100000 filas | 2,28 s | 2,55 s |

La consulta toca ocho veces menos bloques y paga con 4408 kB y alrededor de 12% más de tiempo en cada inserción. El servicio lee el historial con frecuencia y registra un movimiento a la vez, así que la compra vale la pena. Esto se ejecutó en Linux con PostgreSQL 17 en Docker. Tus números serán otros, y la forma del plan también puede serlo.

## Errores comunes

Medir una sola vez: la primera ejecución puede leer del disco lo que la segunda encuentra en memoria, así que repítela. Un índice "por si acaso" en cada columna: cada movimiento paga por todos. Crearlo solo en tu base de datos, a mano: la próxima máquina no lo tiene. Olvidar `ANALYZE` después de cargar muchas filas: el planificador decide con estadísticas viejas.

## Seguridad

`EXPLAIN ANALYZE` ejecuta de verdad la instrucción. Con un `INSERT` o un `DELETE`, el cambio ocurre, a menos que siga un `ROLLBACK`. `CREATE INDEX` también hace que las escrituras de esa tabla esperen hasta que termine. Aquí es breve. En una tabla grande en uso, PostgreSQL tiene `CREATE INDEX CONCURRENTLY`, que es más lento y no puede ejecutarse dentro de una transacción.

## Actividad guiada

1. Una persona del equipo quiere un índice en `warehouse_id`, "porque filtramos por almacén". En el lab, predice si esta consulta lo usará. Después crea el índice `trial`, mide antes y después, anota su tamaño y decide.

```bash
python tools/sql.py "EXPLAIN (ANALYZE, BUFFERS) SELECT warehouse_id, sum(change) FROM movements WHERE warehouse_id = 1 GROUP BY warehouse_id"
python tools/sql.py "CREATE INDEX trial ON movements (warehouse_id); ANALYZE movements"
python tools/sql.py "SELECT pg_size_pretty(pg_relation_size('trial')) AS size"
python tools/sql.py "DROP INDEX trial"
```

2. Otra persona pide un índice en `products.sku`, porque cada petición busca un producto por su `sku`. ¿Qué respondes y cómo lo demuestras?
3. En la primera terminal, ejecuta `python -m alembic upgrade head` y después el `EXPLAIN` de la lección con `product_id = 1`. ¿PostgreSQL usa ahí el índice nuevo? ¿Por qué?

Compara con la [respuesta](../answers/README.es.md#índices-con-evidencia). Para leer mejor los planes, mira [planes de ejecución](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m09/execution-plans/README.es.md).

## Resumen

Di cuál es la pregunta, mide con muchas filas, crea el índice en una migración, mide otra vez y escribe el precio. Un índice que ningún plan usa es solo un costo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Consultas para preguntas reales](../queries-for-real-questions/README.es.md) · [Siguiente: Cambiar una tabla en uso](../changing-a-table-in-use/README.es.md)
