# Quiz Senior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escribe tus respuestas antes de abrir la página de respuestas. Compáralas de forma exacta: una letra, verdadero o falso, o el texto.

## Pregunta 1

Cuatro copias del servicio funcionan detrás de una sola dirección. Para aliviar a PostgreSQL, alguien propone que cada copia guarde en su propia memoria la cantidad disponible de cada producto durante 30 segundos. ¿Dónde es aceptable?

- **A.** En la lista y en la venta, porque el `CHECK` de la tabla frena cualquier saldo por debajo de cero.
- **B.** Solo en la lista, si Marina acepta un número viejo, mientras la venta sigue leyendo la fila bloqueada.
- **C.** En la lista y en la venta, si cada copia borra su número después de cada venta que registra.
- **D.** En ningún lugar, porque un número guardado fuera de la base de datos nunca se puede mostrar a una persona.

## Pregunta 2

Una tabla grande tiene filas viejas que rompen una regla nueva. Verdadero o falso: después del comando de abajo, PostgreSQL también acepta filas nuevas que rompen la regla, hasta que alguien ejecute `VALIDATE CONSTRAINT`.

```sql
ALTER TABLE shelf ADD CONSTRAINT not_below_zero CHECK (units >= 0) NOT VALID;
```

- Verdadero
- Falso

## Pregunta 3

Norte tiene 25 lámparas. Dos personas venden 10 en el mismo momento, cada una con el mismo `UPDATE` único en su propia transacción, en el nivel predeterminado de PostgreSQL. La segunda espera, porque la primera retiene la fila. ¿Qué cantidad devuelve el segundo `UPDATE` después de la primera confirmación?

```sql
UPDATE balances SET quantity = quantity - 10
WHERE product_id = 1 AND warehouse_id = 1 AND quantity >= 10
RETURNING quantity;
```

## Pregunta 4

Marina decide que, un año después de que una persona deja Lumen, su nombre no debe aparecer más. Todavía quiere saber qué movimientos hizo una misma persona. El historial apunta a `users` por `user_id`. ¿Qué cambio le da las dos cosas?

- **A.** Borrar la fila de la persona en `users`, con la opción que también borra lo que apunta a ella.
- **B.** Poner `NULL` en el `user_id` de los movimientos de la persona, y después borrar la fila en `users`.
- **C.** Apuntar los movimientos de todos los que se fueron a un solo usuario, llamado `former`.
- **D.** Conservar la fila y su `id`, y reemplazar el `username` por uno neutro, como `former-7`.

## Pregunta 5

Una migración llena una columna nueva en 3 millones de movimientos con un solo `UPDATE`. Su prueba parte de la versión más vieja, con 5 filas, y pasa. La tienda seguirá vendiendo durante la migración. ¿Qué riesgo no muestra esta prueba?

- **A.** Cuánto duran los bloqueos, y qué peticiones esperan mientras tanto.
- **B.** Si las filas viejas conservan sus valores después del cambio.
- **C.** Si la columna nueva tiene el tipo que los modelos describen.
- **D.** Si la mitad de las filas queda cambiada cuando el `UPDATE` falla.

## Pregunta 6

En una release, un job construye la imagen, la arranca y la prueba. El job siguiente construye de nuevo desde el mismo commit, con la base y los paquetes fijados, y publica esa segunda imagen. Todo está en verde. ¿Qué falta por demostrar?

- **A.** Que los paquetes de la segunda imagen tienen las versiones que eligió el equipo.
- **B.** Nada: el mismo commit con partes fijadas da la misma imagen, byte por byte.
- **C.** Que la imagen publicada arranca, porque nadie ejecutó nunca exactamente esa.
- **D.** Que el código dentro de la segunda imagen es el del commit que tiene la etiqueta.

## Pregunta 7

Después de cada venta, el programa de contabilidad de Lumen debe recibir un mensaje por HTTP. Una venta nunca se puede perder allí, aunque uno de los dos programas se detenga. La contabilidad acepta mensajes repetidos con el mismo número. ¿Qué diseño cumple esta promesa?

- **A.** Llamar a la contabilidad dentro de la transacción de la venta, con un límite de 2 segundos.
- **B.** Escribir el mensaje en una tabla junto con la venta, y que otro proceso lo envíe hasta que funcione.
- **C.** Llamar a la contabilidad justo después de la confirmación, porque entonces la venta ya es segura.
- **D.** Iniciar un hilo que envía el mensaje, para que quien vende no lo espere.

## Pregunta 8

Stockhouse va a responder fuera de la tienda, con HTTPS y tres copias del servicio. Hoy nada cuenta los inicios de sesión fallidos. ¿Qué primera protección frena a quien adivina contraseñas, sin darle una manera de dejar a ana sin trabajar?

- **A.** Desactivar una cuenta después de 5 contraseñas incorrectas, hasta que gerencia la reabra.
- **B.** Contar los inicios fallidos en la memoria de cada copia, y bloquear por un minuto.
- **C.** Subir el costo del hash hasta que cada inicio de sesión tarde unos cinco segundos.
- **D.** Contar por cuenta y por origen en un lugar común, con esperas que crecen y terminan.

## Pregunta 9

Marina dice: "Si la computadora se rompe, podemos teclear de nuevo una hora de papel. Una mañana entera sería demasiado." ¿Qué plan para las copias de la base de datos cumple esto, con prueba?

- **A.** Una copia cada noche en otra máquina, y una restauración ya ensayada y cronometrada.
- **B.** Una copia cada 30 minutos en el mismo disco, con una alerta cuando alguna falla.
- **C.** Una copia cada 30 minutos en otra máquina, y una restauración ya ensayada y cronometrada.
- **D.** Un segundo PostgreSQL que repite cada cambio al instante, en lugar de cualquier copia.

## Pregunta 10

La tabla `products` tiene tres filas, con los `id` 1, 2 y 3, y su columna `id` es `GENERATED ALWAYS AS IDENTITY`. `LAMP-E27` es una de ellas, y nadie más usa la tabla. ¿Qué `id` devuelve la última sentencia?

```sql
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'Again') ON CONFLICT DO NOTHING;
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'Again') ON CONFLICT DO NOTHING;
INSERT INTO products (sku, name) VALUES ('PLUG-3', 'Plug, 3 pins') RETURNING id;
```

## Pregunta 11

Revisas este cambio en la función `once`, cuyo `work` hace toda la operación. Quien lo escribió dice: "ahora una petición rechazada también guarda su respuesta, así que repetirla cuesta menos". `work` lanza `Refusal`, y la transacción está alrededor de `once`. ¿Cuál es el efecto más grave?

```diff
-    answer = work()
+    try:
+        answer = work()
+    except rules.Refusal as refusal:
+        answer = {"refused": refusal.detail}
```

- **A.** Dos peticiones con la misma clave hacen el trabajo, porque la primera ya no espera.
- **B.** Una transferencia rechazada puede conservar la mitad ya escrita, porque ninguna excepción la deshace.
- **C.** La tabla de claves crece más rápido, porque las peticiones rechazadas ahora dejan una fila en ella.
- **D.** Las filas quedan bloqueadas para siempre, porque la transacción nunca descubre que el trabajo falló.

## Pregunta 12

La versión 1.1 se entregó esta mañana, con una operación nueva. Tres copias funcionan detrás de una sola dirección. Desde entonces, cerca de una de cada tres peticiones a la operación nueva responde 404, y las demás funcionan. El código no tiene ningún defecto que puedas reproducir. ¿Qué evidencia buscas primero?

- **A.** La versión que cada copia dice en `GET /health`, preguntada una por una.
- **B.** El plan de las consultas de la operación nueva, con `EXPLAIN`.
- **C.** El número de la última migración, en la tabla `alembic_version`.
- **D.** La respuesta de `GET /ready` en la dirección común, repetida muchas veces.

---

[Guía](../../docs/localized/README.es.md) · [Respuestas](../../quizzes/senior/answers/README.es.md)
