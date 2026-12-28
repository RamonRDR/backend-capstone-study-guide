# Patrones de base de datos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Reglas y consultas en PostgreSQL que mantienen el stock correcto y responden preguntas reales.

## CHECK

Rechaza una fila que rompe una regla simple, sin importar quién escriba: el servicio, un script o una persona.

**Sintaxis**

```sql
CONSTRAINT name CHECK (condition)
```

**Ejemplo**

```text
CHECK (quantity >= 0)

UPDATE balances SET quantity = -1
error: new row for relation "balances" violates check constraint "balances_never_negative"
```

**Cuidado:** Un `CHECK` acepta `NULL`, así que agrega también `NOT NULL`. Además, solo ve una fila: no puede sumar las reservas.

**Aprende:** [Reglas en la base de datos](../../modules/m03/rules-in-the-database/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/ddl-constraints.html#DDL-CONSTRAINTS-CHECK-CONSTRAINTS)

## UNIQUE

Impide dos filas con el mismo valor, también cuando dos peticiones llegan juntas.

**Sintaxis**

```sql
CONSTRAINT name UNIQUE (column)
```

**Ejemplo**

```text
INSERT INTO warehouses (code, name) VALUES ('NORTH', 'x')
error: duplicate key value violates unique constraint "warehouses_code_unique"
DETAIL:  Key (code)=(NORTH) already exists.
```

**Cuidado:** Preguntar antes con un `SELECT` no lo reemplaza. Dos peticiones pueden leer juntas "no existe".

**Aprende:** [Del dominio a las tablas](../../modules/m03/from-domain-to-tables/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/ddl-constraints.html#DDL-CONSTRAINTS-UNIQUE-CONSTRAINTS)

## FOREIGN KEY

Hace que una fila apunte a otra que existe. Un saldo no puede pertenecer a un producto desconocido.

**Sintaxis**

```sql
CONSTRAINT name FOREIGN KEY (column) REFERENCES other_table (id)
```

**Ejemplo**

```text
UPDATE balances SET product_id = 99 WHERE product_id = 1
error: insert or update on table "balances" violates foreign key constraint "balances_product_id_fk"
DETAIL:  Key (product_id)=(99) is not present in table "products".
```

**Cuidado:** PostgreSQL no crea un índice en la columna que apunta. Crea uno solo cuando una pregunta real lo necesite.

**Aprende:** [Reglas en la base de datos](../../modules/m03/rules-in-the-database/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/ddl-constraints.html#DDL-CONSTRAINTS-FK)

## GENERATED ALWAYS AS IDENTITY

Deja que la base de datos numere las filas y rechaza un número elegido a mano.

**Sintaxis**

```sql
id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY
```

**Ejemplo**

```text
INSERT INTO products (id, sku, name) VALUES (9, 'X-1', 'x')
error: cannot insert a non-DEFAULT value into column "id"
DETAIL:  Column "id" is an identity column defined as GENERATED ALWAYS.
```

**Cuidado:** Los números tienen huecos, porque una inserción deshecha también gasta uno. Nunca los uses para contar filas.

**Aprende:** [Del dominio a las tablas](../../modules/m03/from-domain-to-tables/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/ddl-identity-columns.html)

## Period with two edges

Selecciona un mes sin perder la última noche: el comienzo entra, y el comienzo del mes siguiente no.

**Sintaxis**

```sql
WHERE moment >= 'START' AND moment < 'START OF THE NEXT PERIOD'
```

**Ejemplo**

```sql
-- queries/what-was-sold.sql, shortened
WHERE m.reason = 'sale'
  AND m.created_at >= '2026-11-01T00:00:00Z' AND m.created_at < '2026-12-01T00:00:00Z'
```

**Cuidado:** La `Z` significa UTC, y el noviembre de la tienda puede empezar unas horas antes o después. Pregunta qué reloj cuenta.

**Aprende:** [Consultas para preguntas reales](../../modules/m03/queries-for-real-questions/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/datatype-datetime.html#DATATYPE-TIMEZONES)

## LEFT JOIN with coalesce

Mantiene la línea de un producto o almacén que todavía no tiene nada y muestra 0 en lugar de un valor vacío.

**Sintaxis**

```sql
SELECT coalesce(b.column, 0) FROM a LEFT JOIN b ON b.a_id = a.id
```

**Ejemplo**

```sql
-- queries/where-is-everything.sql
SELECT p.sku, w.code AS warehouse, coalesce(b.quantity, 0) AS quantity
FROM products AS p
CROSS JOIN warehouses AS w
LEFT JOIN balances AS b ON b.product_id = p.id AND b.warehouse_id = w.id
ORDER BY p.sku, w.code;
```

**Cuidado:** Una condición sobre la tabla de la derecha va en `ON`. En `WHERE`, elimina las líneas vacías que querías mantener.

**Aprende:** [Consultas para preguntas reales](../../modules/m03/queries-for-real-questions/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/queries-table-expressions.html#QUERIES-JOIN)

## IS DISTINCT FROM

Compara dos valores también cuando uno de ellos es `NULL`. La comprobación entre saldo e historial depende de esto.

**Sintaxis**

```sql
WHERE a IS DISTINCT FROM b
```

**Ejemplo**

```text
-- the end of queries/disagreements.sql: WHERE b.quantity IS DISTINCT FROM h.total
python tools/sql.py queries/disagreements.sql
product_id  warehouse_id  balance  history
(0 rows)
```

**Cuidado:** Con `<>`, un saldo sin historial da `NULL`, y el peor caso desaparece del resultado.

**Aprende:** [Saldo e historial](../../modules/m03/balance-and-history/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/functions-comparison.html)

## sum() OVER

Suma las filas hasta cada una de ellas, para que el historial muestre el saldo después de cada movimiento.

**Sintaxis**

```sql
sum(column) OVER (ORDER BY id)
```

**Ejemplo**

```text
-- queries/what-happened.sql
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
```

**Cuidado:** Ordena por algo único, como `id`. Las filas con el mismo momento mostrarían todas el mismo total.

**Aprende:** [Consultas para preguntas reales](../../modules/m03/queries-for-real-questions/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/tutorial-window.html)

## Index for one question

Hace que una consulta frecuente lea pocas filas. Pon primero la columna que se compara con `=` y después la que da el orden.

**Sintaxis**

```sql
CREATE INDEX name ON table_name (filter_column, order_column)
```

**Ejemplo**

```python
# migrations/versions/0002_movements_by_product.py: the history of one product, the newest first
op.create_index("movements_by_product", "movements", ["product_id", "id"])
```

**Cuidado:** Cada índice hace un poco más lenta cada inserción. Uno que ningún plan usa es solo un costo.

**Aprende:** [Índices con evidencia](../../modules/m03/indexes-with-evidence/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/indexes-multicolumn.html)

## EXPLAIN (ANALYZE, BUFFERS)

Ejecuta una consulta y muestra el plan, el tiempo y los bloques leídos. Es la evidencia a favor o en contra de un índice.

**Sintaxis**

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT ...
```

**Ejemplo**

```text
EXPLAIN (ANALYZE, BUFFERS) SELECT id FROM movements WHERE product_id = 1 ORDER BY id DESC LIMIT 51
(shortened, with 12 movements in the table)
->  Bitmap Index Scan on movements_by_product (actual time=0.233..0.233 rows=8 loops=1)
      Index Cond: (product_id = 1)
Execution Time: 0.327 ms
```

**Cuidado:** `ANALYZE` ejecuta de verdad un `UPDATE` o un `DELETE`. Y un plan con diez filas no dice nada sobre una tabla grande: mide con muchas filas inventadas.

**Aprende:** [Índices con evidencia](../../modules/m03/indexes-with-evidence/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/using-explain.html#USING-EXPLAIN-ANALYZE)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Errores y códigos de estado](../errors-and-status-codes/README.es.md) · [Siguiente: Pasos de migración](../migration-steps/README.es.md)
