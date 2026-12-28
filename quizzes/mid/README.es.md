# Quiz Mid-level

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escribe tus respuestas antes de abrir la página de respuestas. Compáralas de forma exacta: una letra, verdadero o falso, o el texto.

## Pregunta 1

Los datos de ejemplo tienen 7 movimientos, todos registrados antes de que el servicio supiera quién los hizo, así que su `user_id` es `NULL`. La tabla `users` tiene a marina y ana. Alguien quiere saber cuántos movimientos no fueron hechos por marina. ¿Qué número muestra esta consulta?

```sql
SELECT count(*)
FROM movements AS m
LEFT JOIN users AS u ON u.id = m.user_id
WHERE u.username <> 'marina';
```

## Pregunta 2

Alguien reorganizó la función que vende unidades, y ahora empieza con estas líneas. La función `reserve` todavía bloquea el saldo antes de escribir una reserva. Todo ocurre en una transacción con el nivel predeterminado de PostgreSQL. ¿Qué puede salir mal?

```python
reserved = reserved_units(session, product, warehouse)
balance = locked_balance(session, product, warehouse)
after = rules.balance_after(balance, reserved, change, sku, code)
```

- **A.** Nada: las dos lecturas están en la misma transacción, así que ven el mismo momento de los datos.
- **B.** Dos ventas de un producto se bloquean para siempre, porque el bloqueo ahora llega en segundo lugar.
- **C.** Dos ventas simultáneas leen el mismo saldo, porque la primera línea se ejecuta sin bloqueo.
- **D.** Una venta se lleva unidades que alguien apartó mientras ella esperaba el bloqueo del saldo.

## Pregunta 3

Este es el `upgrade` de una migración nueva de Stockhouse, que se ejecuta con su `migrations/env.py`. La última línea falla, porque la columna no existe. Verdadero o falso: después del fallo, PostgreSQL no tiene ni la tabla `shelves` ni el número de esta migración.

```python
def upgrade() -> None:
    op.execute("CREATE TABLE shelves (code text PRIMARY KEY)")
    op.execute("INSERT INTO shelves SELECT code FROM warehouses")
    op.execute("UPDATE shelves SET code = no_such_column")
```

- Verdadero
- Falso

## Pregunta 4

Ana vende 5 cables con la clave `till-2-0107`, y funciona. Más tarde, marina inicia sesión en la misma caja, que por error envía el mismo cuerpo con la misma clave. En Stockhouse, la petición guardada incluye el `id` de la persona. ¿Qué recibe marina?

- **A.** 201 con la respuesta guardada de ana, porque la clave y el cuerpo son iguales.
- **B.** 422, porque la clave pertenece a una petición que hizo otra persona.
- **C.** 201 con una venta nueva, porque cada persona tiene su propio conjunto de claves.
- **D.** 409, porque el stock ya cambió después de la primera venta.

## Pregunta 5

Marina cambia una regla: quien vende solo puede liberar las reservas que hizo, y quien gerencia puede liberar cualquiera. Cada ruta privada ya sabe quién llama. ¿Dónde va la nueva comprobación?

- **A.** En la declaración de la ruta, con una dependencia que mira el rol.
- **B.** En el cuerpo de la petición, que ahora también envía el nombre de quien reservó.
- **C.** En una regla que recibe a la persona y al autor leído junto con la reserva.
- **D.** En la aplicación de quien vende, que oculta el botón en las demás reservas.

## Pregunta 6

Un programa de la tienda se escribió el mes pasado según el contrato de 1.0, y nadie lo va a cambiar. Ignora los campos y las cabeceras que no conoce. ¿Qué cambio puede romperlo?

- **A.** En la respuesta de una venta, `balance` puede ser `null` durante un conteo.
- **B.** En una reserva nueva, `reference` acepta 60 caracteres y no 40.
- **C.** En la lista de productos, `limit` acepta valores hasta 200 y no 100.
- **D.** En cada respuesta, una cabecera nueva dice cuánto tardó el servicio.

## Pregunta 7

Dos ramas pasaron el pipeline, cada una con una migración nueva: una es `0005`, la otra es `0006`, y las dos tienen `down_revision = "0004"`. Las dos entraron en `main`, y ahora `alembic upgrade head` dice que hay varias cabezas (heads). Ninguna base de datos ha ejecutado ninguna de las dos. ¿Cuál es el mejor arreglo?

- **A.** Ejecutar `alembic downgrade 0004` y entregar solo una de ellas en esta versión.
- **B.** Ejecutar el pipeline de nuevo, porque el orden de los dos merges decidió el resultado.
- **C.** Escribir `alembic upgrade 0006` en la entrega, porque es el número más alto.
- **D.** Hacer que `0006` venga después de `0005`, y probar las dos juntas con datos viejos.

## Pregunta 8

La tabla `movements` tiene 200.000 filas de 1.000 productos, y el índice `movements_by_product` sobre `product_id` e `id`, en ese orden. ¿Para qué condición evita este índice leer la mayor parte de la tabla?

- **A.** `WHERE created_at >= '2026-05-01T00:00:00Z'`
- **B.** `WHERE product_id = 7 AND id < 90000 ORDER BY id DESC LIMIT 51`
- **C.** `WHERE product_id + 0 = 7 ORDER BY created_at`
- **D.** `WHERE warehouse_id = 2 ORDER BY created_at DESC LIMIT 51`

## Pregunta 9

Sur tiene un saldo de 25 interruptores, ya sin los que se entregaron. Las reservas de este producto allí están abajo. Una persona que gerencia envía una corrección de -12, y el servicio la rechaza. ¿Qué número está en el campo `available` del rechazo?

```text
reference  quantity  state
ORDER-21         10  open
ORDER-22          4  released
ORDER-23          5  delivered
ORDER-24          6  open
```

## Pregunta 10

Un token deja de funcionar una hora después del inicio de sesión. PostgreSQL compara `expires_at` con su propio reloj. ¿Qué prueba demuestra esta regla con rapidez y da el mismo resultado en cada ejecución?

- **A.** Cambiar la vida de un token a 1 segundo, esperar 1 segundo y esperar 401.
- **B.** Iniciar sesión y comprobar que `expires_in` en la respuesta es exactamente 3600.
- **C.** Iniciar sesión, mover el `expires_at` de su fila al pasado y esperar 401.
- **D.** Reemplazar el reloj de Python por uno falso, adelantado una hora.

## Pregunta 11

Desde que un nuevo informe mensual empezó a ejecutarse, las ventas reciben 503 de vez en cuando. `GET /health` responde 200, y el log tiene esta línea. ¿Qué haces primero?

```json
{"level": "warning", "event": "database unavailable", "reason": "connection failed: ... FATAL:  sorry, too many clients already"}
```

- **A.** Mirar en `pg_stat_activity` quién retiene las conexiones y desde cuándo.
- **B.** Reiniciar PostgreSQL, porque eso cierra todas las conexiones de una vez.
- **C.** Subir `max_connections`, porque el mensaje dice que el límite es bajo.
- **D.** Revisar la contraseña y el puerto en la dirección, porque nadie puede conectarse.

## Pregunta 12

El primer día, tres personas van a teclear el conteo de 4.000 productos en un fin de semana. El equipo no está seguro de que alcance. ¿Qué experimento responde a este riesgo con menos trabajo?

- **A.** Cargar 4.000 filas inventadas con un script y medir cuánto tarda.
- **B.** Construir la pantalla que importa un archivo, y ver si al equipo le gusta.
- **C.** Pedir a una persona que cuente y teclee 50 productos reales, con un reloj.
- **D.** Pedir una estimación a las tres personas, y sumar la mitad por seguridad.

---

[Guía](../../docs/localized/README.es.md) · [Respuestas](../../quizzes/mid/answers/README.es.md)
