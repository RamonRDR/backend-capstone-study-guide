# Datos iniciales

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Cargar datos ficticios que se puedan volver a cargar sin duplicados

## Prerrequisitos

[La primera migración](../first-migration/README.es.md), con la primera terminal en la migración 0001.

## Conceptos

No puedes mostrarle tablas vacías a Marina, y nadie puede comprobar una consulta con ellas. Necesitas datos iniciales: pocos, inventados y con números que puedas sumar a mano. Tres historiales bastan, si incluyen una venta, una corrección, un saldo que llegó a cero y un producto que nunca entró.

La carga se ejecutará más de una vez: en otra máquina, después de una duda, por error. La segunda ejecución no debe añadir nada. Con productos y almacenes es fácil, porque el `sku` y el `code` son únicos: `ON CONFLICT DO NOTHING` omite una fila que ya existe.

Un movimiento no tiene una clave así. Dos ventas iguales son dos ventas reales, así que la base de datos no reconoce una repetida. Otra cosa debe decidir, y aquí es la fila del saldo: su clave es el par, así que solo puede insertarse una vez. Si la inserción del saldo funcionó, el historial es nuevo y sus movimientos entran. Si el saldo ya estaba, su historial también, y la carga lo omite.

Esto funciona porque el saldo y sus movimientos entran en una sola transacción. El costo es que la carga nunca actualiza nada: un nombre nuevo en el archivo no llega a un producto que ya está en la base de datos.

## Ejemplos

Copia `app/seed.py` del hito. Los diccionarios del principio son solo datos. Lee la función `seed`, cuya segunda mitad es esta:

```python
    for (sku, code), history in HISTORY.items():
        place = {"product_id": products[sku], "warehouse_id": warehouses[code]}
        balance = insert(Balance).values(**place, quantity=sum(change for change, _, _ in history))
        # The row of the balance decides: when it already exists, its history does too.
        if session.scalar(balance.on_conflict_do_nothing().returning(Balance.product_id)) is None:
            continue
        for change, reason, moment in history:
            session.add(Movement(**place, change=change, reason=reason, created_at=datetime.fromisoformat(moment)))
            added += 1
        session.flush()
    return added
```

`RETURNING` responde con la fila que se insertó. Cuando no se insertó nada, no hay respuesta, y `session.scalar` devuelve `None`. El saldo es la suma de su propio historial, así que los dos no pueden empezar en desacuerdo.

Copia también las pruebas. El nuevo `conftest.py` crea un esquema llamado `stockhouse_tests`, aplica en él las migraciones y lo borra al final, así que las pruebas nunca tocan tus datos:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.2/app/seed.py app/seed.py
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/conftest.py tests/conftest.py
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/test_database.py tests/test_database.py
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/test_service.py tests/test_service.py
python -m app.seed
python -m app.seed
python tools/sql.py "SELECT * FROM balances ORDER BY product_id, warehouse_id"
python tools/sql.py queries/disagreements.sql
python -m pytest -q
```

## Resultados esperados

Ejecutado en Linux con PostgreSQL 17 en Docker. El tiempo de las pruebas cambia en cada ejecución:

```text
7 movements added.
0 movements added.
product_id  warehouse_id  quantity
1           1             25
1           2             0
2           1             65
(3 rows)
product_id  warehouse_id  balance  history
(0 rows)
..........................                                               [100%]
26 passed in 1.70s
```

Comprueba uno a mano: las lámparas en el Norte son 40, menos 12, menos 3, lo que da 25. El nuevo `tests/test_database.py` también intenta romper cada regla de las tablas y espera el nombre de la restricción. Eso cubre lo que `alembic check` no ve.

## Errores comunes

Preguntar primero "¿hay algún movimiento?" y después cargar: dos ejecuciones al mismo tiempo leen "no". Borrar todo al principio de la carga, para que siempre funcione: una ejecución en la base de datos equivocada borra trabajo real. Datos aleatorios: nadie sabe la respuesta correcta de una consulta. Poner los datos iniciales en una migración: llegarían también a la base de datos real.

## Seguridad

Nunca copies una hoja de cálculo real "solo para las pruebas". Los nombres y precios pasan a vivir en el repositorio para siempre. Aquí todo es inventado, incluidas las fechas.

## Actividad guiada

Usa la terminal del lab, con el esquema en `upgrade head`. Si no estás seguro de su estado, bórralo y créalo de nuevo como en la lección anterior. Escribe cada predicción antes.

1. Ejecuta `python -m app.seed`. Después vende 5 lámparas del Norte y cambia un nombre, con los comandos de abajo. ¿Qué cambiará un segundo `python -m app.seed`?

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT product_id, warehouse_id, -5, 'sale' FROM balances WHERE quantity = 25; UPDATE balances SET quantity = 20 WHERE quantity = 25"
python tools/sql.py "UPDATE products SET name = 'Lamp' WHERE sku = 'LAMP-E27'"
```

2. Ahora cambia el `continue` de `seed` por `pass` y ejecútalo una vez más. ¿Cuántas líneas devolverá `disagreements.sql`? El historial tiene tres lugares, así que mira con atención el que falta.
3. Ejecuta las pruebas con el defecto. ¿Cuál lo encuentra? Pon el `continue` de vuelta.

Compara con la [respuesta](../answers/README.es.md#datos-iniciales).

## Resumen

Los datos iniciales son pocos, inventados y comprobados a mano. Se cargan otra vez sin duplicados porque una clave decide y, donde las filas no tienen clave, el saldo decide por ellas.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: La primera migración](../first-migration/README.es.md) · [Siguiente: Consultas para preguntas reales](../queries-for-real-questions/README.es.md)
