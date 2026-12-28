# Quiz Mid-level: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Pregunta 1

**Respuesta:** `0`

El `LEFT JOIN` conserva los 7 movimientos, con `username` vacío. Después el `WHERE` compara ese `NULL` con un nombre, el resultado es desconocido, y una línea entra solo cuando la condición es verdadera. El informe dice que no existe nada, y ningún error avisa a nadie. Si los desconocidos deben contar, escribe `u.username IS DISTINCT FROM 'marina'`, que da 7. Antes de eso, pregunta si "nadie sabe quién fue" es lo mismo que "no fue marina" para quien lee el informe.

**Lecciones:** [Consultas para preguntas reales](../../../modules/m03/queries-for-real-questions/README.es.md), [Registrar quién lo hizo](../../../modules/m05/who-did-it/README.es.md)

## Pregunta 2

**Respuesta:** D. Una venta se lleva unidades que alguien apartó mientras ella esperaba el bloqueo del saldo.

La venta cuenta las reservas, se detiene en el bloqueo, y mientras tanto alguien aparta 20 lámparas y confirma. La venta continúa con el saldo nuevo y la cuenta vieja. En el nivel predeterminado, cada sentencia ve lo que estaba confirmado cuando empezó, así que estar en una transacción no congela las dos lecturas. El saldo en sí sigue seguro, porque se lee con el bloqueo, así que dos ventas nunca usan el mismo número. Y no hay deadlock con un solo bloqueo para cada venta. La regla: primero bloquea, después lee todo lo que usa la decisión.

**Lecciones:** [Peticiones simultáneas](../../../modules/m04/simultaneous-requests/README.es.md)

## Pregunta 3

**Respuesta:** Verdadero

En PostgreSQL, `CREATE TABLE` pertenece a la transacción como cualquier `INSERT`, y `env.py` ejecuta las migraciones dentro de una sola transacción, junto con el número de la versión. Todo entra o nada entra, así que corriges el archivo y lo ejecutas de nuevo. No todas las bases de datos hacen esto, y algunos comandos de PostgreSQL, como `CREATE INDEX CONCURRENTLY`, se niegan a ejecutarse dentro de una transacción. Una migración que los usa necesita su propio plan para un fallo a la mitad.

**Lecciones:** [Cuándo migrar](../../../modules/m07/when-to-migrate/README.es.md), [Probar migraciones](../../../modules/m06/testing-migrations/README.es.md)

## Pregunta 4

**Respuesta:** B. 422, porque la clave pertenece a una petición que hizo otra persona.

La tabla tiene una fila para cada clave, la envíe quien la envíe, y el servicio compara la petición guardada con la nueva. La persona es parte de ella, así que las dos son distintas y la respuesta es `key-reused`. Darle a marina la respuesta de ana ocultaría una segunda venta, o mostraría a alguien un resultado que es de otra persona. Claves separadas para cada persona serían un diseño posible, pero entonces la persona tendría que ser parte de la clave primaria. El 409 es para el estado del stock, y aquí el servicio rechaza antes de mirar el stock.

**Lecciones:** [Reintentos seguros](../../../modules/m04/safe-retries/README.es.md), [Registrar quién lo hizo](../../../modules/m05/who-did-it/README.es.md)

## Pregunta 5

**Respuesta:** C. En una regla que recibe a la persona y al autor leído junto con la reserva.

La respuesta depende de una fila: quién creó esta reserva. Así que la función lee la reserva con su bloqueo y con `created_by`, y una regla sin HTTP decide con las dos personas y el rol. La declaración de la ruta se ejecuta antes de que alguien lea la fila, así que solo puede decidir lo que depende únicamente del rol. Un nombre en el cuerpo es lo que el cliente dice de sí mismo, y cualquiera puede escribir otro. Un botón oculto es una amabilidad de la pantalla, y la petición se puede enviar sin él.

**Lecciones:** [Permiso en cada operación](../../../modules/m05/permission-on-each-operation/README.es.md), [Quién puede hacer qué](../../../modules/m05/who-may-do-what/README.es.md)

## Pregunta 6

**Respuesta:** A. En la respuesta de una venta, `balance` puede ser `null` durante un conteo.

Lo que entra y lo que sale siguen reglas opuestas. El servicio puede aceptar más que antes, porque el programa viejo sigue enviando lo que siempre envió. No puede responder con algo nuevo en un campo que ya existía: un programa que resta de `balance` recibe `null` el día del conteo y se detiene. El `reference` más largo y el `limit` mayor solo aceptan más, y el programa ignora la cabecera nueva.

**Lecciones:** [Contrato y compatibilidad](../../../modules/m02/contract-and-compatibility/README.es.md), [Probar el contrato](../../../modules/m06/testing-the-contract/README.es.md)

## Pregunta 7

**Respuesta:** D. Hacer que `0006` venga después de `0005`, y probar las dos juntas con datos viejos.

Alembic sigue `down_revision` y no el tamaño del número, así que hoy el historial tiene dos extremos. Como nadie las ha ejecutado, cambiar el `down_revision` de `0006` a `"0005"` vuelve a dar una sola línea, y la prueba muestra si una molesta a la otra. Con `upgrade 0006`, la migración `0005` nunca se ejecutaría, y nadie lo notaría hasta que falte una columna. Volver atrás no quita el segundo extremo, y ejecutar otra vez el pipeline tampoco. Cada rama estaba bien sola: solo una comprobación sobre el resultado del merge ve esto.

**Lecciones:** [El pipeline del proyecto](../../../modules/m07/the-project-pipeline/README.es.md), [Cuándo migrar](../../../modules/m07/when-to-migrate/README.es.md)

## Pregunta 8

**Respuesta:** B. `WHERE product_id = 7 AND id < 90000 ORDER BY id DESC LIMIT 51`

Dentro del índice, las filas del producto 7 están juntas y ya en el orden de `id`. PostgreSQL entra en un punto, camina hacia atrás y se detiene después de 51 filas, sin ordenar. La fecha y el almacén no están en el índice, así que las dos condiciones que los usan leen toda la tabla, incluso con `LIMIT`, porque primero hay que conocer el orden. En `product_id + 0`, el índice tiene la columna y no el resultado de la cuenta. `EXPLAIN` mostró esto aquí con datos inventados: lectura por el índice para la primera, y lectura secuencial para las otras tres.

**Lecciones:** [Índices con evidencia](../../../modules/m03/indexes-with-evidence/README.es.md), [Listas e informes](../../../modules/m04/lists-and-reports/README.es.md)

## Pregunta 9

**Respuesta:** `9`

Solo las reservas abiertas retienen unidades: 10 y 6 son 16, y 25 menos 16 deja 9. Las unidades liberadas están libres otra vez. Las entregadas ya salieron del saldo, así que restarlas de nuevo las contaría dos veces y daría 4. Sumar todas las líneas daría 0. Una corrección sigue la misma regla que una venta, porque las unidades prometidas no están libres, y una persona debe decidir qué cliente espera.

**Lecciones:** [Reservas](../../../modules/m04/reservations/README.es.md), [Reglas de negocio en un solo lugar](../../../modules/m04/business-rules-in-one-place/README.es.md)

## Pregunta 10

**Respuesta:** C. Iniciar sesión, mover el `expires_at` de su fila al pasado y esperar 401.

La regla compara un momento guardado con el ahora. No puedes mover el ahora, pero la fila es tuya, así que cambiar el dato pone la prueba exactamente en la situación que importa. Esperar más o menos lo que vive el token deja el resultado a la velocidad de la máquina. El valor `expires_in` es solo lo que el servicio dice: sin la condición en la consulta, seguiría siendo 3600. Y un reloj falso en Python no cambia nada, porque la comparación ocurre dentro de PostgreSQL.

**Lecciones:** [Un plan de pruebas por riesgo](../../../modules/m06/a-test-plan-by-risk/README.es.md), [Añadir inicio de sesión al servicio](../../../modules/m05/adding-login/README.es.md)

## Pregunta 11

**Respuesta:** A. Mirar en `pg_stat_activity` quién retiene las conexiones y desde cuándo.

PostgreSQL respondió, así que la dirección es correcta: rechazó porque todos los lugares están ocupados. La pregunta es por quién. La vista muestra el programa, el estado y el inicio de cada conexión, y aquí el sospechoso es un informe que abre conexiones y no las cierra. Un reinicio devuelve las ventas por un rato y borra esta evidencia. Un límite mayor cuesta memoria, y un programa que nunca cierra sus conexiones también lo llena. Después de la evidencia, puedes detener el informe para ayudar a la tienda, y corregirlo con calma.

**Lecciones:** [Diagnosticar un fallo](../../../modules/m08/diagnosing-a-failure/README.es.md)

## Pregunta 12

**Respuesta:** C. Pedir a una persona que cuente y teclee 50 productos reales, con un reloj.

La duda es sobre personas, estantes y tecleo, así que el experimento debe incluirlos. Si 50 productos toman 50 minutos, 4.000 toman unas 67 horas de trabajo, o 22 para cada persona, y el plan cambia hoy. El script mide la base de datos, de la que nadie duda. La pantalla de importación son días de trabajo antes de la primera respuesta, y quizá la decisión correcta después de ella. Una estimación con la mitad añadida sigue siendo la misma suposición, solo que más grande. Decide antes de empezar qué resultado cambiaría el plan.

**Lecciones:** [Riesgos e incertidumbres](../../../modules/m01/risks-and-unknowns/README.es.md), [Estimar y replanificar](../../../modules/m01/estimating-and-replanning/README.es.md)

---

[Guía](../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../quizzes/mid/README.es.md)
