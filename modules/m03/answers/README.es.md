# M03: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Del dominio a las tablas

1. Nada en el diseño. Una fila entra en `warehouses`, y sus saldos aparecen cuando llegan los productos.
2. Una fila, en `products`. Con `sku` como clave, los 300 movimientos y los saldos guardan una copia del texto incorrecto, y todo debe cambiar junto. El dominio dice que un `sku` nunca cambia, y esa sigue siendo la regla para los clientes de la API: esto es la corrección de un error al escribir, no un nombre nuevo.
3. Dos filas para lámparas en el Norte, una con 25 y otra con 3. Cada vendedor puede leer una distinta. Si quieres el `id` de todos modos, el par todavía debe ser único, y entonces el `id` no aporta nada.
4. Dos movimientos del mismo producto en el mismo momento chocan, y se rechaza una venta correcta. Puede pasar incluso con un solo usuario: en PostgreSQL, `now()` devuelve el inicio de la transacción, así que una transferencia que registra dos movimientos les da la misma hora a ambos.

[Volver a la lección](../from-domain-to-tables/README.es.md)

## Reglas en la base de datos

1. Los dos primeros son rechazados, y los dos últimos son aceptados:

```text
error: new row for relation "movements" violates check constraint "movements_change_something"
error: new row for relation "movements" violates check constraint "movements_known_reason"
INSERT 0 1
INSERT 0 1
```

2. El nombre vacío pasa porque, para PostgreSQL, un texto vacío es un valor y no `NULL`. Un `CHECK` podría rechazarlo, pero un nombre feo no estropea el conteo, así que la comprobación de la petición se encarga, con un mensaje claro. El hito deja esta regla fuera de la base de datos.

La compra de menos cinco contradice el dominio, donde una compra es una entrada. Antes de añadir un `CHECK` que una el signo con el motivo, pregúntale a Marina qué pasa cuando un cliente devuelve un producto o cuando una compra vuelve al proveedor. Si adivinas ahora, quizá tengas que cambiar la tabla después. El hito deja esta regla al código que registra movimientos. Otra decisión también es buena si escribiste el motivo.

3. La cantidad disponible necesita el saldo y las reservas, así que la regla es del código. `balances_never_negative` queda debajo como última protección. Una transferencia son dos cambios: una transacción en el código los une, y ninguna restricción de este diseño puede ver que falta un lado. El código de un almacén es de la base de datos y ya está ahí: `warehouses_code_unique`.

[Volver a la lección](../rules-in-the-database/README.es.md)

## Saldo e historial

1. La consulta devuelve una línea, con 26 y 20. El historial está bien y coincide con el estante, así que solo cambia el saldo:

```sql
UPDATE balances SET quantity = 20 WHERE product_id = 1 AND warehouse_id = 1;
```

Un movimiento nuevo aquí sería un error: la venta ya está registrada.

2. La consulta no devuelve ninguna línea, porque los dos registros dicen 20 y los dos están mal. Solo el conteo descubre esto. La reparación cambia los dos juntos, y la consulta sigue vacía:

```sql
INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -1, 'correction');
UPDATE balances SET quantity = quantity - 1 WHERE product_id = 1 AND warehouse_id = 1;
```

3. Nada cambia: el saldo sigue en 19, y todavía hay 6 movimientos. La segunda instrucción rompe una regla, y la herramienta ejecuta las dos en una sola transacción, así que PostgreSQL también deshace la primera:

```text
error: new row for relation "balances" violates check constraint "balances_never_negative"
DETAIL:  Failing row contains (1, 1, -11).
```

Así se evita la situación del punto 1, y M04 construye el servicio sobre esto.

[Volver a la lección](../balance-and-history/README.es.md)

## La primera migración

1. Alembic encuentra la columna, y `/ready` respondería 503 con `database not migrated`, porque el servicio pediría una columna que no existe:

```text
FAILED: New upgrade operations detected: [('add_column', None, 'products', Column('barcode', String(length=40), table=<products>, nullable=False))]
```

2. Dice `No new upgrade operations detected.`, y la protección desapareció. Puedes verlo pidiendo la lista a PostgreSQL, que tiene tres nombres en lugar de cuatro, o intentando romper la regla: un saldo de -5 entra.

```sql
SELECT conname FROM pg_constraint
WHERE contype = 'c' AND connamespace = 'lab'::regnamespace
ORDER BY conname;
```

```text
conname
movements_change_something
movements_known_reason
products_sku_format
(3 rows)
```

Alembic tiene una opción que compara los nombres de las restricciones `CHECK`, pero nunca lo que dicen. Una prueba que intenta romper cada regla es más fuerte, y la próxima lección trae una.

3. Un ejemplo de la página, abreviado: "En 0.1, una base de datos vacía contaba como lista. Podríamos comparar el número de la migración, crear las tablas al arrancar o preguntar por las tablas y columnas que usamos. Elegimos la última. La primera detendría una versión antigua que todavía funciona, y la segunda esconde una migración dentro del arranque, donde dos copias podrían ejecutarla juntas. Un tipo o una regla que cambió no se nota, así que las migraciones también necesitan pruebas." La página completa está en `stockhouse/0.2/docs/decisions`, en inglés.

Una buena página tiene el problema que la originó, al menos dos opciones que alguien podría elegir de verdad, el motivo y una consecuencia que no es agradable.

[Volver a la lección](../first-migration/README.es.md)

## Datos iniciales

1. Nada. Responde `0 movements added.`, el saldo sigue en 20 y el nombre sigue siendo `Lamp`. La carga completa lo que falta y respeta lo que hay. Si algún día necesitas corregir nombres desde el archivo, eso es otro comando, con otro nombre, porque sobrescribe el trabajo de alguien.

2. Añade 7 movimientos y no cambia ningún saldo. La consulta devuelve dos líneas:

```text
product_id  warehouse_id  balance  history
1           1             20       45
2           1             65       130
(2 rows)
```

El lugar que falta es el de las lámparas en el Sur. Su historial tiene 20 que entran y 20 que salen, lo que da 0, y dos veces 0 sigue siendo 0. Los movimientos están duplicados ahí y la consulta no puede verlo, así que el informe de lo vendido mostraría 20 lámparas de más. Una comprobación que compara sumas solo encuentra los errores que cambian una suma.

3. `test_a_second_seed_adds_nothing`, porque cuenta los movimientos en lugar de sumarlos:

```text
FAILED tests/test_database.py::test_a_second_seed_adds_nothing - assert 7 == 0
1 failed, 25 passed in 1.67s
```

[Volver a la lección](../seed-data/README.es.md)

## Consultas para preguntas reales

1. A mano: el Norte compró 40 lámparas y 100 cables, lo que da 140, y el Sur compró 20 lámparas. La consulta no necesita el saldo, solo los movimientos:

```sql
SELECT w.code AS warehouse, sum(m.change) AS bought
FROM movements AS m
JOIN warehouses AS w ON w.id = m.warehouse_id
WHERE m.reason = 'purchase'
  AND m.created_at >= '2026-11-01T00:00:00Z' AND m.created_at < '2026-12-01T00:00:00Z'
GROUP BY w.code
ORDER BY w.code;
```

```text
warehouse  bought
NORTH      140
SOUTH      20
(2 rows)
```

Un almacén que no compró nada no aparece. Si Marina necesita verlo con 0, empieza por `warehouses` con un `LEFT JOIN` y pon las condiciones del movimiento en el `ON`.

2. La consulta del hito sigue mostrando solo las 32 lámparas, porque las 22:30 en la tienda son las 01:30 del 1 de diciembre en UTC. Con los bordes de la tienda, aparecen los cables:

```sql
  AND m.created_at >= '2026-11-01T00:00:00-03:00' AND m.created_at < '2026-12-01T00:00:00-03:00'
```

```text
sku       sold
LAMP-E27  32
CABLE-10  5
(2 rows)
```

Un `-03:00` fijo solo es correcto donde el reloj nunca cambia. Donde hay horario de verano, usa el nombre de la zona, como `'2026-11-01'::timestamp AT TIME ZONE 'America/New_York'`, y PostgreSQL encuentra la diferencia de cada fecha.

3. Por ejemplo: "Si alguien vende a las diez y media de la noche del 30 de noviembre, ¿en qué mes debe mostrarla el informe? ¿De qué ciudad es el reloj que debemos seguir?". Los datos guardados no cambian con la respuesta, solo los bordes del informe. Hasta que responda, el hito usa UTC, y el archivo lo dice con la `Z`. Una buena pregunta muestra un caso concreto, no usa palabras técnicas y tiene una respuesta que cambia la consulta.

[Volver a la lección](../queries-for-real-questions/README.es.md)

## Índices con evidencia

1. El plan no cambió. Es un `Parallel Seq Scan` antes y después, con el mismo número de bloques:

```text
->  Parallel Seq Scan on movements
      Filter: (warehouse_id = 1)
size
1368 kB
(1 rows)
```

Con dos almacenes, la mitad de la tabla cumple la condición, y leer todo en orden es más barato que saltar por un índice. La decisión es no: costaría 1368 kB y un poco de tiempo en cada inserción, sin dar nada a cambio. Escribe también cuándo mirarlo otra vez: con muchos almacenes o con una consulta que pida un almacén y un período corto.

2. Ya existe. PostgreSQL crea un índice para cada `UNIQUE`, porque lo necesita para encontrar valores repetidos. El plan en el lab lo demuestra:

```bash
python tools/sql.py "EXPLAIN SELECT name FROM products WHERE sku = 'TEST-500'"
```

```text
Index Scan using products_sku_unique on products  (cost=0.28..8.29 rows=1 width=16)
```

3. No. La tabla tiene 7 filas en un solo bloque, y leer ese bloque es más barato que leer antes el índice:

```text
Sort  (cost=1.15..1.16 rows=5 width=15)
  Sort Key: id
  ->  Seq Scan on movements  (cost=0.00..1.09 rows=5 width=15)
        Filter: (product_id = 1)
```

El índice existe, y PostgreSQL elige en cada consulta. Por eso la evidencia vino del lab y no de los datos iniciales.

[Volver a la lección](../indexes-with-evidence/README.es.md)

## Cambiar una tabla en uso

1. La tabla tal como se midió:

| Después de | A inserta | B inserta | C inserta |
|---|---|---|---|
| Expandir | Sí | Sí | No: `name` todavía es obligatoria |
| Mover | No: `label` ahora es obligatoria | Sí | Sí |
| Contraer | No | No: `name` ya no existe | Sí |

Léela como una escalera: A y B, después B y C, después C. La versión B es el puente, y ningún paso acepta A y C juntas.

2. El paso de mover, en una transacción, y el paso de contraer:

```sql
-- Move
UPDATE products SET label = name WHERE label IS NULL;
ALTER TABLE products ALTER COLUMN label SET NOT NULL;
ALTER TABLE products ALTER COLUMN name DROP NOT NULL;

-- Contract
ALTER TABLE products DROP COLUMN name;
```

Si olvidaste `DROP NOT NULL`, la versión C falla hasta el paso de contraer, y no puedes tener B y C lado a lado. Si una fila llegó después del `UPDATE`, PostgreSQL rechaza la segunda línea con `column "label" of relation "products" contains null values`. Ese rechazo es útil: todavía hay alguna A activa.

3. No. Responde `ready`, porque la columna `name` todavía está, pero cada inserción de A falla. `/ready` demuestra que las columnas se pueden leer, no que la versión puede escribir. Lo que te protege es el orden de los pasos, y `/ready` es solo una segunda comprobación. Probar una migración con datos es tema de M06.

4. Todas las pruebas pasan, el verificador no encuentra nada mal, y el último comando no muestra ninguna diferencia, salvo las carpetas `__pycache__`:

```text
DROP SCHEMA
32 passed in 2.38s
Milestone 0.2, database running: 0 problem(s).
```

La misma comparación con `app`, `queries`, `tools` y `tests` muestra solo lo que cambiaste a propósito, como los espacios alrededor de la dirección, de M00. Si la comparación nombra una migración `0003`, la escribiste en la carpeta equivocada: bórrala de ahí.

[Volver a la lección](../changing-a-table-in-use/README.es.md)
