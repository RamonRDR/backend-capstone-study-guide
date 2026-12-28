# Simulacro de entrevista Senior: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Diseña un servicio pequeño a partir de un pedido

"La pérdida está clara: dos profesores, una sala, una hora. La sala vacía es un segundo problema, y los alumnos son un 'quizá', así que los dejo fuera y escribo por qué.

Mis preguntas son las que cambian el diseño. ¿Las clases empiezan en cualquier minuto, o en bloques fijos? ¿Se repiten cada semana? ¿Quién puede cancelar la reserva de otra persona? ¿Qué hace la escuela si el sistema se detiene una hora? Supongamos las respuestas: cualquier hora, casi siempre semanales, solo la secretaría, y una lista impresa en la puerta.

Los nombres: `room`, `teacher` y `booking`, con un inicio, un fin y un estado, `booked` o `cancelled`. Las operaciones: ver las reservas de un día, reservar, cancelar. Una reserva que no cabe recibe 409 y dice cuál está allí.

La regla que importa es que dos reservas de una sala no se superpongan. Preguntar primero y escribir después deja un hueco. PostgreSQL tiene una restricción de exclusión exactamente para esto: misma sala, intervalos de tiempo que se superponen, solo para el estado `booked`. La otra manera es bloquear la fila de la sala antes de la comprobación. Elijo la restricción, porque también protege de un script escrito a mano, y traduzco su rechazo en el 409. El precio es una extensión, `btree_gist`, y una regla que menos gente conoce. El fin no pertenece al intervalo, así que de 10 a 11 y de 11 a 12 caben.

Las clases semanales son una decisión: registraría una reserva para cada fecha, creadas juntas, en una transacción. Mover una clase es entonces fácil, y cambiar todo el semestre da más trabajo. La hora es la del reloj en la pared de la escuela, así que guardo la zona horaria y pruebo un cambio de hora.

La primera porción es una sala, un día, reservar y rechazar, con la prueba de dos profesores a la vez. La secretaría puede verla en una semana. Para las salas vacías, primero contaría: un botón 'el profesor no vino' durante un mes, antes de cualquier liberación automática. Dejo fuera a los alumnos, los pagos y los mensajes, cada uno con una señal para mirarlo de nuevo."

**Rúbrica**

- Parte de la pérdida y la separa de los deseos
- Hace pocas preguntas cuyas respuestas cambian el diseño, y declara suposiciones
- Protege la superposición contra dos peticiones simultáneas, y compara dos maneras
- Trata el tiempo con cuidado: el límite entre dos clases, la repetición o la zona horaria
- Termina con una primera porción que se puede mostrar y una lista de lo que queda fuera

## Etapa 2: Una entrega que salió mal después de una migración

"Dos cosas salieron mal, y las mantengo separadas. La primera es el orden de la entrega: el índice nuevo ya está en la base de datos, y la versión 1.0 no lo conoce. Cuando rompe la regla, PostgreSQL rechaza, y 1.0 no tiene respuesta para eso, así que da 500. `/ready` dice que sí porque busca tablas y columnas, y no falta ninguna.

La segunda es peor: la propia regla. Un pedido con lámparas y cables es trabajo normal, y el índice acepta solo una línea para cada referencia. Así que terminar la entrega no lo resuelve. El 500 se volvería un 409 amable, y el cliente seguiría sin cables.

En los próximos diez minutos, detengo el reemplazo y aviso a las tiendas: 'anoten el segundo producto en papel, el primero está registrado'. Después pongo 1.0 de vuelta en la copia que tiene 1.1, y solo entonces elimino el índice. El orden importa: 1.1 nombra el índice en su `ON CONFLICT`, y sin él cada reserva allí fallaría. Con 1.0 en todas, eliminar un índice no pierde ninguna fila, y las reservas funcionan como ayer. Lo compruebo con un pedido real de dos productos, y no con `/ready`.

La base de datos dice entonces 0005 y el índice no está, así que lo anoto ahora. La corrección es una migración nueva, 0006, que acepta las dos situaciones. No edito 0005, porque una base de datos ya la ejecutó.

Mañana, le pregunto al cliente para qué era la regla. Probablemente para el mismo producto dos veces en un pedido, por dos clics. Entonces el índice tiene la referencia, el producto y el almacén. Las filas viejas se buscan antes de la entrega. Y el código que entiende el rechazo sale una versión antes que el índice. En la revisión, busco qué dejó pasar esto: ningún ejemplo de la regla tenía un pedido con dos productos, y ninguna prueba ejecutó la versión vieja con las tablas nuevas. No buscaría quién lo hizo."

**Rúbrica**

- Explica el 500: la versión vieja se encuentra con una regla que no conoce
- Nota que la propia regla es incorrecta, así que seguir adelante no ayuda
- Pone de vuelta el código viejo antes de que el índice salga, y dice que no se pierde ninguna fila
- Les dice a las tiendas qué hacer mientras tanto y comprueba con un caso real
- Cambia el proceso, con una migración nueva y un orden mejor, sin culpar a una persona

## Etapa 3: La lista lenta

"Las dos propuestas pueden ser correctas, y ninguna dice qué está lento. La palabra que me ayuda es 'sábados'. Algo es distinto ese día: más gente, más ventas o una tarea que se ejecuta a la misma hora.

Empiezo por el log, que tiene la ruta y los milisegundos de cada petición. ¿Solo esta lista está lenta, o todo? Si todo está lento, la consulta no es la causa, y miro las conexiones, el procesador y qué más funciona en esa máquina. Si solo la lista está lenta, ejecuto `EXPLAIN (ANALYZE, BUFFERS)` en una copia con la cantidad real de filas, porque un plan con diez productos no dice nada.

Miraría dos sospechosos. Uno son peticiones que esperan una conexión, porque cada copia del servicio tiene un número pequeño de ellas. Entonces la consulta es rápida, y la petición es lenta. El otro es una suma sobre reservas que crecieron, lo que un índice o una página más pequeña resuelve.

La caché es mi último paso y no el primero. Mostraría cantidades viejas en el día de más movimiento, exactamente cuando importan, así que el cliente tendría que aceptarlo. El servidor más grande es honesto cuando la medición muestra una máquina realmente llena, y cuesta dinero cada mes.

Al final de la tarde, quiero un número de antes, un cambio y un número de después, o una frase clara: 'todavía no lo sé, y el sábado esta medición nos lo dirá'. También preguntaría qué tan rápido es suficiente. Un segundo puede estar bien."

**Rúbrica**

- Usa la diferencia entre los días como primera pista
- Separa una consulta lenta de una petición que espera
- Mide con datos realistas antes de elegir
- Dice el precio de la caché y el del servidor más grande
- Define qué es lo bastante rápido, y qué se informa al final de la tarde

## Etapa 4: Un cambio grande y una fecha cercana

"Hablaría antes de escribir. Cuarenta comentarios en una pantalla enseñan menos que media hora juntos. Empezaría por lo que está bien, algo concreto, y después diría el objetivo: 'el viernes quiero que los dos durmamos bien después de esta entrega'.

Después lo dividimos. Los cambios de nombre van a un cambio propio, que se revisa en diez minutos. El resto son unas 700 líneas, y pido primero la parte con la regla principal. Ahí es donde un error le cuesta dinero al cliente, así que ahí leo cada línea.

La prueba que falta no la escribiría por mi cuenta de noche. La escribimos juntos el jueves por la mañana: yo muestro cómo la prueba retiene la fila, y la persona escribe el caso. Si falla, encontramos el defecto dos días antes que el cliente.

Si no alcanza para el viernes, aviso al cliente el jueves y no el viernes, con una parte más pequeña que está lista. La fecha es responsabilidad mía y no de la persona Junior. La prueba de la regla no es lo que recortamos.

Y miro mi propia parte. Un cambio de 1.400 líneas significa que nadie miró durante días. La próxima vez, pido un primer cambio pequeño el segundo día, y lo digo como regla del equipo, no como castigo para una persona."

**Rúbrica**

- Habla con la persona, y empieza por algo concreto que está bien
- Divide el cambio para que la parte riesgosa reciba la atención
- Mantiene la prueba de la regla principal, y enseña mientras la escribe
- Avisa al cliente temprano, con algo más pequeño que ofrecer
- Cambia la manera de trabajar, y asume una parte de la responsabilidad

## Etapa 5: Abrir el servicio hacia afuera

"Primero pregunto qué necesitan en casa. Si es solo mirar las cantidades, puedo abrir la lectura y dejar las ventas dentro de la tienda, y eso cambia mucho el riesgo.

Antes del lunes, cuatro cosas. HTTPS, con un proxy delante del servicio, porque hoy una contraseña cruza la red legible. Un límite para los inicios de sesión fallidos, porque afuera cualquiera puede intentar. Las cuentas de práctica y la contraseña pública no pueden existir allí, y el servicio ya se niega a arrancar con esa contraseña. Y la base de datos y las páginas de administración quedan cerradas hacia afuera: solo se abre el puerto del proxy. Lo comprobaría con un teléfono fuera de la tienda, y no solo leyendo la configuración.

Lo siguiente puede esperar algunas semanas, con fecha: un segundo factor para gerencia, alertas cuando fallan muchos inicios de sesión, y una manera de que cada persona cambie su contraseña sin ayuda.

Un teléfono perdido lo trato ahora, porque va a ocurrir: el token termina en una hora, y desactivar a la persona lo detiene de inmediato. Alguien en la tienda debe saber hacerlo, o a quién llamar.

Si no alcanza, digo: 'El lunes podrán ver las cantidades en casa. Vender desde casa llega una semana después, porque hoy alguien podría leer una contraseña en el camino y vender en nombre de Ana. Si necesita las ventas el lunes, puedo abrirlas para dos personas, en teléfonos que nosotros preparamos.'

Ella decide qué necesita la tienda. Mi parte es decir el riesgo en una frase que ella entienda, y no abrirlo en silencio."

**Rúbrica**

- Pregunta qué se necesita en casa e intenta abrir menos
- Pone el tráfico cifrado y el límite de intentos antes del lunes
- Cierra todo lo que no necesita responder afuera, y lo comprueba desde afuera
- Separa lo que puede esperar, con fecha y razón
- Le explica el riesgo a Marina con sus palabras y ofrece un paso más pequeño

**Lecciones:** [Escribir requisitos](../../../../modules/m01/requirements/README.es.md), [Elegir entre alternativas](../../../../modules/m02/choosing-between-options/README.es.md), [Reglas en la base de datos](../../../../modules/m03/rules-in-the-database/README.es.md), [Índices con evidencia](../../../../modules/m03/indexes-with-evidence/README.es.md), [Peticiones simultáneas](../../../../modules/m04/simultaneous-requests/README.es.md), [Revisión básica de seguridad](../../../../modules/m05/basic-security-review/README.es.md), [Volver a una versión anterior](../../../../modules/m07/going-back/README.es.md), [Cuándo migrar](../../../../modules/m07/when-to-migrate/README.es.md), [Diagnosticar un fallo](../../../../modules/m08/diagnosing-a-failure/README.es.md), [Revisión con rúbrica](../../../../modules/m08/review-with-a-rubric/README.es.md)

---

[Guía](../../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../../interviews/mocks/senior/README.es.md)
