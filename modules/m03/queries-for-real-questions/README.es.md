# Consultas para preguntas reales

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Responder a las preguntas del cliente con una consulta cada una y comprobar el resultado a mano

## Prerrequisitos

[Datos iniciales](../seed-data/README.es.md), con los datos iniciales cargados en la primera terminal y el `continue` de vuelta en su lugar.

## Conceptos

Marina no pide tablas. Pregunta "¿dónde está todo?", "¿por qué el Norte tiene 25 lámparas?" y "¿qué vendimos en noviembre?". Cada pregunta se convierte en una consulta en un archivo, con el nombre de la pregunta. Si una pregunta necesita tres consultas y una hoja de cálculo, el diseño de las tablas probablemente está mal, y ahora es el momento barato de descubrirlo.

Una consulta que se ejecuta no es una consulta correcta. Antes de escribirla, cuenta la respuesta a mano con los siete movimientos de `app/seed.py`. Así la consulta tiene con qué compararse. Incluye lo que es fácil perder: un producto que nunca entró, un saldo que llegó a cero.

Los meses esconden una trampa. `timestamptz` guarda un momento, no una fecha de calendario de pared. La última noche de noviembre en la tienda puede ser ya diciembre en UTC. Así que un mes es un inicio y un fin, y los dos necesitan zona horaria. Escribe el fin como "antes del primero de diciembre". Así no se pierde ningún último segundo, y la consulta no depende de cuántos días tiene el mes.

## Ejemplos

Empieza por las pruebas, que guardan las respuestas contadas a mano. Tres de ellas fallan, porque los archivos no existen:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/test_queries.py tests/test_queries.py
python -m pytest -q tests/test_queries.py
```

Crea `queries/where-is-everything.sql`. Empieza con todos los pares posibles, para que nada desaparezca:

```sql
-- How many units of each product are in each warehouse? A product with none still appears.
SELECT p.sku, w.code AS warehouse, coalesce(b.quantity, 0) AS quantity
FROM products AS p
CROSS JOIN warehouses AS w
LEFT JOIN balances AS b ON b.product_id = p.id AND b.warehouse_id = w.id
ORDER BY p.sku, w.code;
```

Después `queries/what-happened.sql`, donde una función de ventana suma los cambios hasta cada línea:

```sql
-- Why does North have this number of lamps? One line per movement, with the balance after it.
SELECT to_char(m.created_at AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS day, m.reason, m.change,
       sum(m.change) OVER (ORDER BY m.id) AS balance
FROM movements AS m
JOIN products AS p ON p.id = m.product_id
JOIN warehouses AS w ON w.id = m.warehouse_id
WHERE p.sku = 'LAMP-E27' AND w.code = 'NORTH'
ORDER BY m.id;
```

Y `queries/what-was-sold.sql`, con los dos bordes del mes:

```sql
-- How many units of each product were sold in November 2026?
SELECT p.sku, -sum(m.change) AS sold
FROM movements AS m
JOIN products AS p ON p.id = m.product_id
WHERE m.reason = 'sale'
  AND m.created_at >= '2026-11-01T00:00:00Z' AND m.created_at < '2026-12-01T00:00:00Z'
GROUP BY p.sku
ORDER BY sold DESC, p.sku;
```

```bash
python tools/sql.py queries/where-is-everything.sql
python tools/sql.py queries/what-happened.sql
python tools/sql.py queries/what-was-sold.sql
python -m pytest -q
```

## Resultados esperados

Ejecutado en Linux con PostgreSQL 17 en Docker:

```text
sku       warehouse  quantity
CABLE-10  NORTH      65
CABLE-10  SOUTH      0
LAMP-E27  NORTH      25
LAMP-E27  SOUTH      0
SWITCH-1  NORTH      0
SWITCH-1  SOUTH      0
(6 rows)
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
(3 rows)
sku       sold
LAMP-E27  32
(1 rows)
```

A mano: 12 lámparas salieron del Norte y 20 del Sur, lo que da 32. Los 35 cables se vendieron el 2 de diciembre, así que quedan fuera. Todas las pruebas pasan: `32 passed` en total.

## Errores comunes

Unir `products` con `balances` y también con `movements` y después sumar `quantity`: cada saldo se repite una vez por cada movimiento, y las 25 lámparas se vuelven 125. Usar `BETWEEN` con el último día del mes: ese día termina en su primer segundo. Cambiar el número esperado de una prueba hasta que pase: antes, cuenta otra vez a mano.

## Seguridad

Estos archivos solo leen. Si una pregunta parece necesitar un `UPDATE`, no es una pregunta. Los valores están fijos en los archivos porque nadie de fuera los completa. Cuando un valor venga de una petición, en M04, irá como parámetro y nunca dentro del texto del SQL.

## Actividad guiada

1. Marina pregunta: "¿cuántas unidades compró cada almacén en noviembre?". Cuenta la respuesta a mano con `app/seed.py` y anótala. Después escribe `bought.sql` fuera de `queries`, ejecútalo y compara.
2. En la terminal del lab, empieza de nuevo el esquema, migra y carga los datos iniciales. Después registra una venta de 5 cables en la última noche de noviembre, en una tienda tres horas por detrás de UTC:

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason, created_at) SELECT product_id, warehouse_id, -5, 'sale', '2026-11-30T22:30:00-03:00' FROM balances WHERE quantity = 65; UPDATE balances SET quantity = 60 WHERE quantity = 65"
```

Predice qué dice ahora `what-was-sold.sql` y compruébalo. Después cambia una copia de la consulta para que noviembre sea el noviembre de esa tienda.

3. ¿Qué noviembre es el correcto? Escribe la pregunta que le enviarías a Marina, sin las palabras UTC y zona horaria.

Compara con la [respuesta](../answers/README.es.md#consultas-para-preguntas-reales).

## Resumen

Una pregunta, una consulta, una respuesta contada a mano antes. Mantén los ceros a la vista y dale a cada mes un inicio, un fin y una zona horaria.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Datos iniciales](../seed-data/README.es.md) · [Siguiente: Índices con evidencia](../indexes-with-evidence/README.es.md)
