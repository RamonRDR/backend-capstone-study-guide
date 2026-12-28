# Quiz Junior: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Pregunta 1

**Respuesta:** C. El camión salió sin su lista el viernes.

Un hecho es algo que ocurrió y que alguien podría mostrarte: un camión, en un día, sin su lista. La impresora es la solución que Marina imaginó, así que es un deseo, y una lista en el teléfono quizá también sirva. "Suele" convierte un caso en una costumbre que nadie mencionó, así que es una buena pregunta para Marina. El deber del servicio de imprimir es una conclusión tuya, a dos pasos de lo que se dijo.

**Lecciones:** [El cliente y el pedido](../../../modules/m00/the-client-and-the-request/README.es.md), [Hacer las preguntas correctas](../../../modules/m01/asking-the-right-questions/README.es.md)

## Pregunta 2

**Respuesta:** `3`

Las dos uniones dan 6 líneas, una para cada producto en cada almacén, y `count(*)` las cuenta todas. `count(b.quantity)` cuenta solo las líneas donde esa columna tiene un valor. Los tres pares sin fila en `balances` traen `NULL` y quedan fuera. El 0 de las lámparas en Sur es un valor como cualquier otro, así que cuenta: "cero unidades" y "ninguna fila" son dos hechos distintos.

**Lecciones:** [Consultas para preguntas reales](../../../modules/m03/queries-for-real-questions/README.es.md)

## Pregunta 3

**Respuesta:** A. `POST /counts`, que responde 201 con el conteo nuevo

Cada conteo es una cosa nueva que permanece, así que el cliente pide al servidor que cree uno y recibe 201. Un `PUT` a una sola dirección reemplaza lo que hay allí, y el conteo del mes pasado desaparecería. Un `GET` no debe cambiar nada: un navegador o una herramienta puede repetirlo sin preguntar a nadie. El nombre con el verbo dentro repite lo que el método ya dice, y "ok" no le cuenta al cliente qué conteo se creó.

**Lecciones:** [Recursos y operaciones](../../../modules/m02/resources-and-operations/README.es.md)

## Pregunta 4

**Respuesta:** Falso

La fila entra. La comparación de `NULL` con 0 no es verdadera ni falsa: es desconocida, y un `CHECK` solo rechaza lo que es falso. Por eso `quantity` en Stockhouse tiene dos protecciones. `NOT NULL` rechaza el número que falta, y el `CHECK` rechaza el número negativo. Ninguna hace el trabajo de la otra.

**Lecciones:** [Reglas en la base de datos](../../../modules/m03/rules-in-the-database/README.es.md)

## Pregunta 5

**Respuesta:** D. El comando recibe una respuesta de HTTP, cuando solo necesita saber qué falta.

La función sabe que falta un producto. El número 404 es la manera en que HTTP lo dice, y un comando no tiene HTTP. Con `NotFound` de `app/rules.py`, cada uno que llama decide cómo decirlo: `app/errors.py` lo convierte en 404, y el comando muestra una frase. La importación funcionaría fuera de un servidor, cualquier excepción deshace la transacción, y el tiempo de una capa más no se nota.

**Lecciones:** [Capas y dependencias](../../../modules/m02/layers-and-dependencies/README.es.md), [Reglas de negocio en un solo lugar](../../../modules/m04/business-rules-in-one-place/README.es.md)

## Pregunta 6

**Respuesta:** `4`

Cada vuelta del bucle abre su propia transacción. La primera termina bien, así que `PLUG-3` se queda. En la segunda, la fila ya estaba insertada, y la excepción cruza `transaction` antes de la confirmación, así que solo esa fila desaparece. La respuesta 3 necesitaría una sola transacción alrededor de todo el bucle. La respuesta 5 significaría que capturar la excepción afuera también salva lo que ella deshizo.

**Lecciones:** [Registrar movimientos](../../../modules/m04/recording-movements/README.es.md), [Transferencias y transacciones](../../../modules/m04/transfers-and-transactions/README.es.md)

## Pregunta 7

**Respuesta:** B. El par `warehouse_id` y `weekday`

Una fila es "un almacén en un día de la semana", así que el par es lo que la hace distinta de todas las demás. Solo con `warehouse_id`, Norte tendría una única fila para toda la semana. Un `id` siempre es nuevo, así que dos lunes de Norte entrarían con dos números. Con `opens_at` en la clave, las 8:00 y las 9:00 del mismo lunes son dos claves distintas, que es exactamente el error que hay que evitar.

**Lecciones:** [Del dominio a las tablas](../../../modules/m03/from-domain-to-tables/README.es.md)

## Pregunta 8

**Respuesta:** B. La hora, la ruta, el estado y el número de la petición

La hora, la ruta, el estado y el número los escribe el servicio, así que nadie puede poner un secreto en ellos, y bastan para contar los rechazos. El campo `username` parece inofensivo, pero con prisa la gente escribe la contraseña en la casilla equivocada. Cuatro letras hacen que una contraseña sea mucho más fácil de adivinar. El nivel `debug` solo decide cuándo se escribe la línea: el día que alguien lo active, entran todas las contraseñas.

**Lecciones:** [Secretos del servicio](../../../modules/m05/secrets-of-the-service/README.es.md), [Logs que responden preguntas](../../../modules/m08/logs-that-answer-questions/README.es.md)

## Pregunta 9

**Respuesta:** D. 40, aceptado, y 41, rechazado

El último valor aceptado y el primero rechazado están a los dos lados del límite. Con `< 40`, el 40 se rechaza y la prueba falla. Con el límite 41, el 41 se acepta y la prueba falla. El par 39 y 40 nunca mira los rechazos, y 41 y 42 nunca miran lo que se debe aceptar, así que cada uno deja pasar un error. Con 1 y 100, los dos errores pasan, porque los dos números están lejos del límite.

**Lecciones:** [Probar las reglas](../../../modules/m06/testing-the-rules/README.es.md), [Criterios de aceptación](../../../modules/m01/acceptance-criteria/README.es.md)

## Pregunta 10

**Respuesta:** `5e0b7c93d1f2486a`

Tres hechos de la queja deben encontrarse en una línea: la persona 2, la ruta de la entrega y un fallo del servicio, que es un estado que empieza con 5. La primera línea tiene la persona y la ruta correctas, pero 409 es un rechazo: el servicio funcionó y dijo que no. El otro 500 es de la persona 3. Con el número en la mano, la línea `defect` con el mismo número dice cuál fue el error.

**Lecciones:** [Logs que responden preguntas](../../../modules/m08/logs-that-answer-questions/README.es.md)

## Pregunta 11

**Respuesta:** A. La imagen está bien: tiene solo lo que el servicio necesita para funcionar.

La imagen instala `runtime.txt`, y las herramientas de las pruebas viven en `dev.txt`. La carpeta `tests` tampoco se copia. Nada está roto: las pruebas se ejecutan fuera de la imagen, con los paquetes de `dev.txt`. Construir de nuevo da el mismo contenido. El usuario sin root lee los paquetes del servicio sin problema, puesto que el propio servicio funciona. Y añadir `pytest` a `runtime.txt` enviaría a la tienda una herramienta que nadie usa allí y que alguien debe actualizar.

**Lecciones:** [Una imagen para Stockhouse](../../../modules/m07/an-image-for-stockhouse/README.es.md)

## Pregunta 12

**Respuesta:** C. "Quien vende ve las reservas abiertas de un producto, con la referencia de cada una."

Para probar que no se cumple, mostrarías una reserva abierta del producto que falta en la lista, o una línea sin su referencia. Para "simple", "lo que importa", "completa" y "práctica", cada persona que lee tiene una respuesta distinta, así que la discusión solo espera el día de la entrega. El índice es parte de una solución, y "lo más rápido posible" no tiene un número que pueda fallar.

**Lecciones:** [Escribir requisitos](../../../modules/m01/requirements/README.es.md), [Issues e hitos](../../../modules/m01/issues-and-milestones/README.es.md)

---

[Guía](../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../quizzes/junior/README.es.md)
