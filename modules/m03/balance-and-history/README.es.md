# Saldo e historial

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Mantener un historial que explique el saldo y demostrar que ambos coinciden

## Prerrequisitos

[Reglas en la base de datos](../rules-in-the-database/README.es.md), con la terminal del lab abierta y la decisión 0002, de M02, en `docs/decisions/`.

## Conceptos

En M02 decidiste guardar el saldo y también su historial. El precio de esa decisión era conocido: dos lugares pueden no coincidir. Ninguna restricción lo impide, porque la regla abarca muchas filas. Lo que puedes hacer es encontrar cada desacuerdo con una consulta y ejecutarla cuando quieras.

La consulta tiene dos detalles en los que es fácil equivocarse:

- `FULL JOIN` conserva las filas de los dos lados. Aparece un saldo sin ningún movimiento, y también un historial sin saldo.
- `IS DISTINCT FROM` compara incluso cuando un lado es `NULL`. Con `<>`, el resultado de esa comparación es desconocido, y los peores casos desaparecen de la respuesta.

Cuando los dos no coinciden, no te limites a igualar los números. Primero cuenta el estante, porque es el que dice qué lado está mal. Si al historial le falta algo, añade un movimiento con el motivo `correction`. Si el saldo está mal, ponlo en la suma del historial. En ambos casos, los movimientos antiguos se quedan como están.

## Ejemplos

Crea la carpeta `queries` y, dentro, el archivo `disagreements.sql`:

```sql
-- Does the history explain every balance? A correct database returns no line.
SELECT product_id, warehouse_id, b.quantity AS balance, h.total AS history
FROM balances AS b
FULL JOIN (
    SELECT product_id, warehouse_id, sum(change) AS total
    FROM movements
    GROUP BY product_id, warehouse_id
) AS h USING (product_id, warehouse_id)
WHERE b.quantity IS DISTINCT FROM h.total
ORDER BY product_id, warehouse_id;
```

En la terminal del lab, quita los restos de la lección anterior y registra un historial corto de lámparas en el Norte, primero sin el saldo:

```bash
python tools/sql.py "DELETE FROM movements; DELETE FROM balances"
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 40, 'purchase'), (1, 1, -12, 'sale'), (1, 1, -3, 'correction')"
python tools/sql.py queries/disagreements.sql
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 1, 25)"
python tools/sql.py queries/disagreements.sql
```

Ahora alguien encuentra una lámpara más en el estante y edita el saldo directamente. Encuentra el desacuerdo y repáralo con una corrección:

```bash
python tools/sql.py "UPDATE balances SET quantity = 26 WHERE product_id = 1 AND warehouse_id = 1"
python tools/sql.py queries/disagreements.sql
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 1, 'correction')"
python tools/sql.py queries/disagreements.sql
```

## Resultados esperados

Las cuatro respuestas de la consulta, en orden. En la primera, el saldo todavía no existe:

```text
product_id  warehouse_id  balance  history
1           1                      25
(1 rows)

product_id  warehouse_id  balance  history
(0 rows)

product_id  warehouse_id  balance  history
1           1             26       25
(1 rows)

product_id  warehouse_id  balance  history
(0 rows)
```

El estante tiene 26, y ahora el historial dice por qué. Los tres movimientos antiguos no cambiaron. Esto se ejecutó en Linux con PostgreSQL 17 en Docker.

## Errores comunes

Editar o borrar un movimiento antiguo para que la suma cuadre: el informe del mes pasado cambia en silencio. Reparar el saldo automáticamente cada noche: los números parecen correctos, y el defecto que los estropea sigue vivo. Leer una respuesta vacía como "el inventario está bien": solo dice que los dos registros coinciden.

## Seguridad

`DELETE` sin `WHERE` vacía la tabla. Aquí se ejecuta en `lab`, con filas inventadas. Comprueba en qué terminal estás antes de cada comando que borra: `python tools/sql.py "SHOW search_path"` responde `lab` en la correcta.

## Actividad guiada

Continúa en el lab, donde los dos lados dicen 26. Para cada situación, en este orden, predice la respuesta de `disagreements.sql` y después escribe y ejecuta la reparación:

1. Un script registró una venta de 6 lámparas en `movements` y se detuvo antes de cambiar el saldo. El estante tiene 20. Inserta el movimiento de -6 para crear la situación.
2. Después de esa reparación, alguien cuenta el estante y encuentra 19: una lámpara se rompió, y nadie lo registró.
3. Envía una venta de 30 con su movimiento y su saldo en un solo comando, como abajo. ¿Qué queda después en cada tabla?

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -30, 'sale'); UPDATE balances SET quantity = quantity - 30 WHERE product_id = 1 AND warehouse_id = 1"
```

Compara con la [respuesta](../answers/README.es.md#saldo-e-historial).

## Resumen

El historial explica el saldo, y una consulta demuestra que ambos coinciden. Cuenta primero, repara el lado que está mal y nunca reescribas el pasado.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Reglas en la base de datos](../rules-in-the-database/README.es.md) · [Siguiente: La primera migración](../first-migration/README.es.md)
