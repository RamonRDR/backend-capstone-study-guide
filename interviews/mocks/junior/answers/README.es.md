# Simulacro de entrevista Junior: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Presenta un servicio que construiste

"Stockhouse es el stock de una empresa ficticia con dos almacenes. Su gerente había vendido 12 lámparas que no existían, porque dos personas miraron la misma hoja de cálculo. Así que el servicio tiene una promesa principal: lo que sale estaba realmente disponible. Es una API en FastAPI con PostgreSQL. Registra compras, ventas, transferencias y unidades apartadas, y cada número se puede explicar con su historial.

La parte más difícil fue la venta de dos personas a la vez. Mi primera versión pasaba todas las pruebas, porque las pruebas enviaban una petición a la vez. Escribí una que hace que dos peticiones se encuentren, la vi fallar, y solo entonces lo corregí con un bloqueo en la fila del saldo.

No demuestra que el servicio soporte muchos usuarios, porque nunca medí eso, ni cómo trabajo en equipo, porque lo hice por mi cuenta con una guía. Lo que puedes comprobar es el README, las pruebas y una página que dice lo que todavía falta, como HTTPS."

**Rúbrica**

- Empieza por el problema del cliente, antes de cualquier tecnología
- Cuenta una dificultad como historia: qué falló, cómo se vio, qué cambió
- Dice al menos una cosa que el proyecto no demuestra
- Es honesto sobre la ayuda recibida y nombra algo que se puede comprobar
- Termina en tres minutos, sin recorrer todas las rutas

## Etapa 2: Lee una función

"Para `NORTH` responde 90, y está bien. Para `EAST` no hay ninguna fila en los saldos, y la suma de ninguna fila en SQL es `NULL` y no 0, así que `units` es `None` y el cliente recibe `null`. Para `WEST` el resultado es exactamente el mismo, y esto me preocupa más: un almacén vacío y un error de tecleo se ven iguales.

Yo haría dos cosas. Primero, buscar el almacén y rechazar con `NotFound` cuando no existe, para que la ruta responda 404. El proyecto ya tiene `warehouse_id` para eso. Después pondría `func.coalesce` alrededor de la suma, para que un almacén vacío dé 0.

Escribiría tres pruebas, una para cada caso, y vería fallar las dos últimas antes del cambio. También preguntaría si sumar lámparas y metros de cable tiene sentido para quien pidió este número. Quizá necesita una línea para cada producto."

**Rúbrica**

- Responde 90 para el primer caso y explica que la suma de ninguna fila es `NULL`
- Nota que un almacén vacío y un código desconocido dan la misma respuesta
- Rechaza el código desconocido con 404 y da 0 para el vacío
- Nombra una prueba para cada uno de los tres casos
- Lee el código en voz alta antes de proponer un cambio

## Etapa 3: Dos personas vendieron la última unidad

"Las dos peticiones leyeron 1 antes de que alguna escribiera. Cada una tenía razón con lo que había leído, y las dos escribieron 0. El saldo ni siquiera se ve extraño, así que la tienda lo descubre en el estante. La transacción no ayuda aquí: hace que las escrituras de una petición vayan juntas, pero no hace esperar a otra petición.

Yo leería la fila con `SELECT ... FOR UPDATE`, dentro de la misma transacción. La primera petición retiene la fila hasta su confirmación. La segunda espera un momento, lee 0 y es rechazada. La persona ve 'no hay suficientes unidades, 0 disponibles', con el estado 409, y puede decirle algo verdadero al cliente.

No usaría un bloqueo en Python, porque una segunda copia del servicio no lo vería. El costo es que las ventas de la misma lámpara forman una fila, así que la transacción debe ser corta. Y escribiría una prueba que retiene la fila, envía la segunda venta y espera hasta que la base de datos diga que está bloqueada. Enviar dos peticiones juntas y esperar que se encuentren demuestra poco."

**Rúbrica**

- Explica el orden: las dos leyeron antes de que una escribiera
- Dice por qué la transacción sola no lo evita
- Propone una protección en la base de datos, y no en la memoria de un proceso
- Describe lo que ve la segunda persona, con un número que ayuda
- Nombra un costo de la elección o una manera de probarla

## Etapa 4: Una frase que no está clara

"La palabra que no entiendo es 'viejos'. Puede ser un producto que lleva mucho tiempo en el estante, uno que nadie compra o uno que el proveedor ya no fabrica. Cada uno es una consulta distinta, y el último ni siquiera está en los datos. Así que empezaría con: 'cuénteme de la última vez que un producto viejo fue un problema'. Un caso real suele responder tres preguntas a la vez.

Después preguntaría qué harían con el aviso: ¿bajar el precio, devolverlo, dejar de comprarlo? ¿Y quién lo lee, y cada cuánto? Si una persona decide una vez al mes, basta una lista, y nadie necesita mensajes todos los días.

Después de la llamada, escribiría dos o tres frases con un ejemplo, como 'ninguna venta en los últimos 90 días, con unidades en algún almacén', y se las enviaría para confirmar. No empezaría el código mientras el número 90 fuera solo una suposición mía."

**Rúbrica**

- Encuentra la palabra con más de un sentido y da al menos dos lecturas
- Pregunta por un caso real o por la decisión que hay detrás del aviso
- No usa ninguna palabra técnica en las preguntas
- Devuelve un ejemplo escrito para que lo confirmen antes del código

## Etapa 5: Viernes, cinco de la tarde

"Primero leería el fallo, porque la segunda ejecución no explicó la primera. Copiaría el mensaje a una issue antes de que desaparezca. Después dedicaría poco tiempo, digamos veinte minutos, a dos preguntas: ¿también falla sin mi cambio, si lo repito varias veces? ¿Y depende del tiempo, del orden o de dos peticiones que se encuentran?

Si falla también en `main`, mi cambio no es la causa, y lo diría con la evidencia, no con 'pasó la segunda vez'. Si no lo puedo saber, esperaría hasta el lunes, ya que nadie pierde nada sin este cambio en un fin de semana. Si alguien lo necesitara hoy, le explicaría lo que sé y lo que no sé a quien decide. Todavía estoy aprendiendo a juzgar esto, así que pediría ayuda temprano y no a las siete."

**Rúbrica**

- Lee y guarda el primer fallo antes de cualquier cosa
- Comprueba si también ocurre sin el cambio
- Compara lo que se pierde por esperar con lo que se pierde por un error
- Dice con claridad lo que sabe y lo que no sabe, y pide ayuda

**Lecciones:** [Qué es un capstone](../../../../modules/m00/what-is-a-capstone/README.es.md), [Hacer las preguntas correctas](../../../../modules/m01/asking-the-right-questions/README.es.md), [Consultas para preguntas reales](../../../../modules/m03/queries-for-real-questions/README.es.md), [Peticiones simultáneas](../../../../modules/m04/simultaneous-requests/README.es.md), [Un plan de pruebas por riesgo](../../../../modules/m06/a-test-plan-by-risk/README.es.md), [La demostración](../../../../modules/m08/the-demonstration/README.es.md)

---

[Guía](../../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../../interviews/mocks/junior/README.es.md)
