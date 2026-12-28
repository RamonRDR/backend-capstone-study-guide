# Simulacro de entrevista Mid-level: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Una decisión y su precio

"Guardo cada saldo en una tabla, junto al historial que lo explica. Es el mismo hecho en dos lugares, así que mucha gente estaría en desacuerdo.

Las opciones eran solo el número, solo el historial, o los dos. Solo el número es simple, pero la gerente quería saber por qué un número es el que es. Solo el historial no se puede contradecir, pero cada venta sumaría una lista que siempre crece, y no habría una única fila que bloquear cuando dos personas venden a la vez.

Elegí los dos, cambiados en una sola transacción y por una sola función. El precio es que pueden no coincidir si alguien escribe en las tablas a mano, así que hay una consulta que busca diferencias, y se ejecuta después de las pruebas.

Lo cambiaría si el bloqueo del saldo se volviera una fila de espera que la gente nota, por ejemplo con un producto muy popular. Entonces mediría primero, y miraría una actualización más corta o dividir el saldo. Lo escribí en un registro de decisión, así que quien venga después puede estar en desacuerdo con las razones y no solo con el código."

**Rúbrica**

- Elige una decisión que tiene una alternativa real
- Reconoce a las opciones rechazadas sus ventajas reales
- Conecta la razón con una necesidad del cliente, no con un gusto
- Nombra el precio que se paga hoy
- Dice qué evidencia reabriría la decisión

## Etapa 2: Una funcionalidad en medio de la entrega

"No respondería 'sí, es pequeño' ni 'no, es tarde'. Preguntaría: '¿qué va a hacer con ese número ese día?' Si paga una comisión, un número incorrecto es grave. Si es curiosidad, puede esperar. Después: '¿quién lo puede ver?', porque a alguien puede no gustarle que los demás vean su número.

Supongamos que es para la comisión, una vez al mes. Yo diría: 'Entiendo por qué lo necesita. Este primer mes, puedo enviarle los números de la base de datos ese día, comprobados a mano. La página en el sistema llegaría dos semanas después de las transferencias. Si prefiere la página el mismo día, las transferencias salen, y las tiendas siguen llamándose. ¿Qué le duele más?'

Después de la llamada, escribiría la respuesta y la enviaría, porque una decisión por teléfono cambia en la memoria de los dos lados. Abriría una issue con un ejemplo, la pondría en el plan y mantendría legible el plan viejo. El equipo también debe saberlo el mismo día.

No prometería trabajar de noche en silencio. Si la estimación de las transferencias ya estaba en riesgo, este es el momento de decirlo, y no dos días antes de la fecha."

**Rúbrica**

- Pregunta para qué sirve el número antes de hablar de tamaño
- Ofrece una manera pequeña de cumplir la fecha sin la funcionalidad completa
- Muestra qué sale si esto entra, y deja que el cliente elija
- Deja las pruebas y la calidad fuera de la negociación
- Deja la decisión por escrito y avisa al equipo

## Etapa 3: Revisa un cambio

"El punto más grave es el `delete`. El historial es la manera en que este servicio explica un número, y la venta realmente se registró. Después de deshacer, nadie sabe que existió ni quién la quitó. Yo añadiría un movimiento con el cambio opuesto, la persona que lo hizo y el número del movimiento que deshace.

Segundo, dos clics. Las dos peticiones leen el movimiento, las dos cambian el saldo, y el segundo `delete` no encuentra nada y no se queja. Diez lámparas vuelven dos veces, y aparecen 35 donde había 25. Una restricción de unicidad en la columna que dice qué se deshizo dejaría pasar solo una.

Tercero, quién puede hacerlo, y qué. Cualquier persona que vende puede deshacer una corrección de gerencia, así que la regla de las correcciones tiene una puerta trasera. Deshacer un lado de una transferencia rompe el otro lado. Y deshacer una compra retira unidades sin preguntar si se vendieron o se apartaron. Si se vendieron, el `CHECK` rechaza y el cliente ve 500. Si se apartaron, pasa en silencio.

Cosas menores: un número que no existe da 500 y no 404, y la lógica está en la ruta, mientras que `change_balance` ya tiene el bloqueo y la regla.

Empezaría la revisión diciendo que la necesidad es correcta y que el saldo cambia en una sola sentencia, lo que es bueno. Y le haría una pregunta a Marina: ¿hasta cuándo puede alguien deshacer?"

**Rúbrica**

- Pone primero el historial perdido, o da una buena razón para otro orden
- Descubre que dos peticiones devuelven las unidades dos veces
- Encuentra la puerta abierta: correcciones, transferencias o compras que no se deshacen como una venta
- Propone un diseño que usa lo que el proyecto ya tiene
- Separa lo que bloquea el cambio de lo que es un detalle, con respeto por quien lo escribió

## Etapa 4: Demuéstralo con una prueba

"Iniciar dos hilos y esperar suerte no basta, porque uno puede terminar antes de que el otro empiece, y la prueba pasaría sin la restricción. Así que la propia prueba hace el papel de la primera petición.

Registro una venta de 10. Después la prueba abre su propia conexión con PostgreSQL, empieza una transacción, bloquea el saldo e inserta el movimiento opuesto, sin confirmar. Ahora envío la petición de deshacer por la API en otro hilo. Debe detenerse, porque la primera retiene lo que necesita. Le pregunto a PostgreSQL, con `pg_blocking_pids`, hasta que diga que alguien espera a mi conexión, con un límite de algunos segundos para que la prueba falle y no se quede colgada. Entonces actualizo el saldo y confirmo.

La API continúa, descubre que la venta ya se deshizo y responde 409. Compruebo el estado, no solo la respuesta: el saldo volvió a 25, hay exactamente un movimiento opuesto, y el historial todavía explica el saldo.

Al final, quito la restricción por un momento y ejecuto la prueba. Si todavía pasa, no demuestra nada. No usaría un mock de la base de datos, porque el bloqueo y la restricción son exactamente lo que quiero ver."

**Rúbrica**

- Explica por qué dos hilos solos dependen de la suerte
- Hace que la prueba retenga algo y espera un hecho, no un tiempo
- Comprueba el saldo y el historial, no solo la respuesta
- Ve fallar la prueba sin la protección

## Etapa 5: Una queja con un número

"El log dice qué y dónde, y no por qué. El usuario 2 envió una reserva, y la base de datos rechazó una escritura con un `IntegrityError`: alguna restricción dijo que no, y el código no lo esperaba. La línea 94 de `stock.py` me dice qué `INSERT` fue. El servicio y la base de datos funcionan, porque otras reservas pasan, así que no reinicio nada.

El log no tiene los valores, a propósito. Así que le pido a la persona el producto, el almacén, la cantidad y la referencia. Después listo las restricciones de la tabla `reservations` en la base de datos real y las comparo con las migraciones. Si hay una que el código no conoce, alguien la creó a mano o lo hizo una migración más nueva.

Con los valores, repito la petición en mi entorno, con las mismas restricciones, hasta ver el mismo error. Entonces viene una prueba que falla, y la decisión: o la regla es correcta y el servicio debe responder 409 con un motivo, o la regla es incorrecta y sale de la base de datos en una migración. Esa es una pregunta para el cliente, no para mí.

A la persona le digo hoy: 'no se reservó nada, y nada se perdió. Por favor, anote esta en papel, y envíeme el producto y el número del pedido. Antes de las cuatro le cuento lo que encontré.' Y lo hago a las cuatro, aunque no tenga la respuesta."

**Rúbrica**

- Lee en las líneas lo que se sabe: persona, ruta, tipo de error, lugar
- Dice lo que falta en el log y se lo pide a la persona
- Compara las restricciones de la base de datos real con las del código
- Repite el fallo y escribe una prueba antes del arreglo
- Le da a la persona una manera de trabajar hoy y una hora para la próxima noticia

**Lecciones:** [Registros de decisiones](../../../../modules/m02/decision-records/README.es.md), [Estimar y replanificar](../../../../modules/m01/estimating-and-replanning/README.es.md), [Alcance y lo que queda fuera](../../../../modules/m01/scope-and-non-goals/README.es.md), [Saldo e historial](../../../../modules/m03/balance-and-history/README.es.md), [Permiso en cada operación](../../../../modules/m05/permission-on-each-operation/README.es.md), [Probar peticiones simultáneas](../../../../modules/m06/testing-simultaneous-requests/README.es.md), [Diagnosticar un fallo](../../../../modules/m08/diagnosing-a-failure/README.es.md)

---

[Guía](../../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../../interviews/mocks/mid/README.es.md)
