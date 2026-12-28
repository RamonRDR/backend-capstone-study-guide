# Preguntas de entrevista técnica: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Pregunta 1

**Una regla del negocio puede vivir en el código o en una restricción de la base de datos. ¿Cómo decides?**

Pregunto dos cosas: ¿la regla necesita información de más de una fila, y qué pasa si algún camino la olvida? En un servicio de existencias, "el código de un producto nunca se repite" cabe en una restricción única. La base de datos ve cada inserción, también la de un script o la de dos peticiones juntas, así que confío más en ella que en una búsqueda antes de insertar. "Vender solo lo que está disponible" necesita el saldo y las reservas abiertas, así que la escribo en el código, dentro de una transacción, donde puedo probarla sin una base de datos.

Muchas veces uso los dos. El código da un rechazo claro con la cantidad disponible, y una comprobación de que el saldo nunca es negativo queda debajo, para el día en que el código tenga un defecto. El costo es una regla en dos lugares, que deben cambiar juntos. Depende de quién escribe en la base de datos: cuantos más programas lo hacen, más quiero la regla allí.

**Rúbrica**

- Da una regla que cabe en una restricción y una que no, con el motivo
- Dice que una búsqueda antes de insertar falla con dos peticiones juntas
- Usa la base de datos como última protección, y el código para un rechazo claro
- Nombra el costo de tener la regla en dos lugares

**Lecciones:** [Reglas en la base de datos](../../../modules/m03/rules-in-the-database/README.es.md), [Reglas de negocio en un solo lugar](../../../modules/m04/business-rules-in-one-place/README.es.md)

## Pregunta 2

**¿Cuándo responde una API 401, cuándo 403 y cuándo 404? Da un ejemplo de cada uno.**

Pienso en lo que el cliente puede hacer después. 401 quiere decir "no sé quién eres": el token falta, es incorrecto o caducó, e iniciar sesión ayuda. 403 quiere decir "sé quién eres, y no puedes hacer esto". Por ejemplo, una persona que vende intenta corregir las existencias, y solo puede un gerente. Iniciar sesión otra vez no cambia nada. 404 quiere decir que la cosa no está, como un código de producto que nadie registró.

Compruebo en este orden: primero quién llama, después el permiso, después la cosa. Así, alguien sin token siempre recibe 401 y no descubre qué códigos existen. Hay un caso que depende: cuando hasta la existencia es privada, como el pedido de otro cliente, prefiero 404 en lugar de 403, porque 403 confirma que el pedido existe. En una tienda donde todos los que venden ven todos los productos, eso solo haría los errores más difíciles de entender.

**Rúbrica**

- Relaciona cada estado con lo que el cliente puede hacer después
- Separa quién llama de lo que esa persona puede hacer
- Dice el orden de las comprobaciones y lo que evita revelar
- Conoce un caso en que se usa 404 en lugar de 403, y cuándo no vale la pena

**Lecciones:** [Permiso en cada operación](../../../modules/m05/permission-on-each-operation/README.es.md), [Un solo formato de error](../../../modules/m02/one-error-format/README.es.md)

## Pregunta 3

**Un servicio tiene `/health` y `/ready`. ¿Por qué son dos, y qué saldría mal con uno solo?**

Responden preguntas distintas. `/health` dice que el proceso está activo, y no pregunta a nadie más. `/ready` dice que el servicio puede hacer su trabajo ahora, así que en mi proyecto pregunta a la base de datos si están las tablas que usa esta versión.

La diferencia importa porque la reacción es distinta. Cuando un proceso no está activo, reiniciarlo ayuda. Cuando está activo y no está listo, reiniciar normalmente no ayuda: el problema es la base de datos o una migración, y lo que tiene sentido es dejar de enviar peticiones y mirar allí. Si tuviera solo `/health` y este preguntara a la base de datos, una parada de un minuto podría hacer que una herramienta reiniciara todas las copias sanas del servicio. Si tuviera solo el simple, llegarían peticiones a un servicio que solo puede responder 503.

Lo que debe comprobar `/ready` depende del servicio. Pongo en él solo aquello sin lo que ninguna petición puede vivir, y lo mantengo barato, porque se pregunta todo el tiempo.

**Rúbrica**

- Define los dos estados con una frase para cada uno
- Dice que la reacción es distinta: reiniciar, o dejar de enviar peticiones
- Explica el daño de una comprobación de vida que pregunta a la base de datos
- Elige qué pregunta la comprobación de listo, y la mantiene barata

**Lecciones:** [Ejecutar el primer hito](../../../modules/m00/running-the-first-milestone/README.es.md), [Todo con un comando](../../../modules/m07/everything-with-one-command/README.es.md), [Diagnosticar un fallo](../../../modules/m08/diagnosing-a-failure/README.es.md)

## Pregunta 4

**Las pruebas podrían usar un PostgreSQL real, una base de datos más ligera en memoria o un sustituto escrito por ti. ¿Qué elegirías?**

Empiezo por lo que la prueba debe demostrar. Una regla como "una venta saca como máximo lo que está disponible" es una función que recibe números, así que sus pruebas no necesitan base de datos y se ejecutan en milisegundos.

Cuando el comportamiento depende de la base de datos, uso la misma que corre en la tienda. En mi proyecto las promesas importantes son de ese tipo: una restricción rechaza un código repetido, un bloqueo de fila hace esperar a la segunda venta, una migración conserva las filas antiguas. Un sustituto solo repetiría lo que yo creo sobre PostgreSQL, y una base de datos más ligera tiene otros tipos y otros bloqueos. Las pruebas podrían pasar allí mientras el servicio real vende la misma lámpara dos veces.

El precio es un servidor activo y una suite más lenta. Pago menos creando las tablas una vez y vaciándolas antes de cada prueba. Si el código usara solo consultas simples, o si el otro lado fuera una empresa de pagos, un sustituto tendría sentido, con algunas pruebas contra lo real.

**Rúbrica**

- Separa las reglas que no necesitan base de datos del comportamiento que sí la necesita
- Nombra algo que solo muestra la base de datos real, como un bloqueo o una restricción
- Admite el precio y dice cómo reducirlo
- Da un caso en que un sustituto es la buena elección

**Lecciones:** [Probar con PostgreSQL](../../../modules/m06/testing-with-postgresql/README.es.md), [Probar las reglas](../../../modules/m06/testing-the-rules/README.es.md), [Un plan de pruebas por riesgo](../../../modules/m06/a-test-plan-by-risk/README.es.md)

## Pregunta 5

**¿Qué garantiza una transacción, y qué no garantiza? Usa una operación que cambia dos tablas.**

Una transacción hace que varios cambios valgan como uno. Cuando alguien registra una venta, mi servicio baja el saldo y añade una línea al historial. Si se corta la luz entre los dos, o si una regla rechaza el segundo, la base de datos no guarda ninguno. Nadie ve un saldo sin su explicación, y después del commit los dos quedan, también cuando el servidor se reinicia.

No garantiza que mi decisión fuera correcta. En el nivel por defecto de PostgreSQL, dos transacciones pueden leer 25 unidades, decidir que 20 pueden salir y escribir, las dos. Cada una está completa, y las existencias están mal. Para eso necesito un bloqueo en la fila antes de leerla, o una comprobación en el momento de escribir.

Tampoco llega fuera de la base de datos. Un correo que ya se envió no vuelve cuando la transacción se deshace. Por eso mantengo la transacción corta, solo con lo que debe cambiar junto, y hago el resto después del commit.

**Rúbrica**

- Explica el todo o nada con dos cambios concretos
- Dice que dos transacciones completas todavía pueden dar juntas un resultado incorrecto
- Nombra una protección para ese caso, como un bloqueo
- Sabe que un efecto fuera de la base de datos no se deshace

**Lecciones:** [Transferencias y transacciones](../../../modules/m04/transfers-and-transactions/README.es.md), [Registrar movimientos](../../../modules/m04/recording-movements/README.es.md)

## Pregunta 6

**¿Por qué usar migraciones, si alguien puede ejecutar un `ALTER TABLE` a mano en la base de datos?**

El comando a mano cambia una base de datos, en un día, y deja el conocimiento en una persona. Una migración es el mismo cambio escrito en un archivo numerado, en el repositorio. Mi máquina, el pipeline y la tienda ejecutan los mismos pasos en el mismo orden, y cada base de datos recuerda en qué paso está. La revisión del código también ve el cambio de la tabla.

La parte que más valoro es la prueba. Puedo crear las tablas de la versión antigua, poner filas en ellas, ejecutar la migración y comprobar que nada se perdió. Una columna obligatoria sin valor solo falla cuando hay filas.

Nunca edito una migración que otra base de datos ya ejecutó, porque allí no se ejecutaría otra vez: escribo una nueva. También leo lo que generó la herramienta, porque, cuando cambio un nombre, cree que una columna desapareció y otra nació. En una emergencia puede hacer falta un comando a mano, y entonces escribo la migración que dice lo mismo.

**Rúbrica**

- Dice que cada base de datos recibe los mismos pasos en el mismo orden
- Menciona la revisión o el historial del cambio
- Prueba con filas que ya existen, y no solo con una base de datos vacía
- Nunca edita una migración que ya se ejecutó en otro lugar

**Lecciones:** [La primera migración](../../../modules/m03/first-migration/README.es.md), [Probar migraciones](../../../modules/m06/testing-migrations/README.es.md), [Datos iniciales](../../../modules/m03/seed-data/README.es.md)

## Pregunta 7

**¿Cómo debe guardar un servicio las contraseñas de sus usuarios, y por qué cifrarlas no es una buena respuesta?**

El servicio no debería poder leerlas. El cifrado lo puede deshacer quien tiene la clave, así que un servidor robado entrega todas las contraseñas. Guardo un hash, que va en una sola dirección, hecho por una función lenta a propósito, como scrypt, Argon2 o bcrypt. Una función rápida como SHA-256 dejaría a alguien con una copia de la tabla probar un número enorme de intentos por segundo.

Cada contraseña recibe además su propia sal, un valor aleatorio guardado junto al hash. Dos personas con la misma contraseña tienen entonces filas distintas, y una tabla de respuestas ya hechas no sirve de nada. En el inicio de sesión calculo otra vez con la misma sal y comparo.

El resto importa igual. La contraseña nunca entra en un log ni en un error, y un nombre incorrecto y una contraseña incorrecta reciben la misma respuesta. La función lenta también cuesta memoria y tiempo en mi propio servicio, así que la mido. Si la empresa ya tiene un proveedor de identidad, prefiero no guardar contraseñas.

**Rúbrica**

- Explica la dirección única, en contraste con algo que una clave deshace
- Pide una función lenta y dice contra qué
- Dice qué resuelve la sal
- Deja la contraseña fuera de logs y errores, o prefiere no guardarla

**Lecciones:** [Añadir inicio de sesión al servicio](../../../modules/m05/adding-login/README.es.md), [Secretos del servicio](../../../modules/m05/secrets-of-the-service/README.es.md)

## Pregunta 8

**Todas las pruebas de un proyecto pasan. ¿Qué demuestra eso, y cómo averiguas si son buenas pruebas?**

Demuestra solo que el código hace lo que piden esas pruebas, en los casos que alguien recordó. Una suite vacía también pasa. Así que hago otra pregunta: si el código estuviera mal, ¿alguien lo notaría?

La manera más simple de saberlo es ver fallar la prueba. Cuando reparo un defecto, escribo la prueba antes y la ejecuto mientras el defecto sigue allí. Para una suite que ya existe, elijo una regla que costaría dinero, la rompo a propósito y ejecuto las pruebas. En mi proyecto quité el bloqueo de la venta, y las pruebas comunes siguieron en verde, porque envían una petición a la vez. Faltaba una prueba con dos peticiones.

También leo lo que compara cada prueba. "El estado es 200" dice poco si el saldo en la base de datos está mal. La cobertura me ayuda a encontrar código que nadie ejecuta, pero cuenta una línea aunque ninguna prueba mire su resultado. Hasta dónde llegar depende del riesgo: no rompo todas las líneas, solo lo que dolería.

**Rúbrica**

- Dice que el verde vale solo para los casos que alguien escribió
- Ve fallar la prueba, o rompe el código a propósito
- Comprueba el resultado, como el saldo, y no solo el estado
- Da a la cobertura su valor real y elige por el riesgo

**Lecciones:** [Evaluar la suite](../../../modules/m06/judging-the-suite/README.es.md), [Tu ritmo de trabajo](../../../modules/m00/working-rhythm/README.es.md)

## Pregunta 9

**Compara un bloqueo de la fila con una comprobación optimista, como un número de versión. ¿Cuándo usas cada uno?**

Con un bloqueo, leo la fila con `FOR UPDATE`, y quien llega después espera hasta que termina mi transacción. Con una comprobación optimista, nadie espera: leo la fila y su versión, y escribo solo si la versión sigue siendo la misma. Si no, alguien la cambió antes, y debo decidir otra vez.

Elijo por dos cosas: con qué frecuencia dos personas quieren la misma fila, y cuánto tarda la decisión. En una venta, la decisión tarda milisegundos, y en una hora de mucho trabajo muchas cajas quieren el mismo producto. Un bloqueo corto es simple allí: cada uno espera y después ve el número verdadero. Con la comprobación optimista, muchos fallarían y lo intentarían otra vez.

Cuando una persona abre un formulario y lo guarda diez minutos después, un bloqueo sería terrible, porque una conexión y una fila esperarían a un ser humano. Allí uso la versión, y muestro "alguien cambió esto, mira otra vez". En los dos casos pruebo con un orden que yo controlo, y los bloqueos de varias filas siguen siempre el mismo orden.

**Rúbrica**

- Dice quién espera y quién lo intenta otra vez en cada uno
- Decide por la frecuencia de los choques y por la duración de la decisión
- Nunca mantiene un bloqueo mientras una persona piensa
- Menciona el orden de los bloqueos o una prueba del caso simultáneo

**Lecciones:** [Peticiones simultáneas](../../../modules/m04/simultaneous-requests/README.es.md), [Probar peticiones simultáneas](../../../modules/m06/testing-simultaneous-requests/README.es.md)

## Pregunta 10

**Un cliente puede enviar la misma petición dos veces. ¿Cuándo basta una restricción única, y cuándo necesitas una clave de idempotencia?**

Pregunto si dos peticiones iguales pueden ser reales las dos. Dos productos con el mismo código no pueden, así que una restricción única detiene el segundo. El cliente recibe un 409, lee que el producto existe, y nada se duplicó.

Dos ventas de 10 lámparas pueden ser reales las dos: dos clientes querían lo mismo. Solo el cliente sabe que está repitiendo, así que envía una `Idempotency-Key`, nueva para cada intención y la misma en cada repetición. Guardo la clave, la petición y la respuesta en la misma transacción que la venta. La repetición recibe la primera respuesta, y no un error, que es la otra ventaja sobre la restricción. La misma clave con otro cuerpo se rechaza.

La clave también está protegida por una restricción única, así que una se construye sobre la otra. El costo es una tabla que crece y una decisión sobre cuánto tiempo guardarla. Si el cliente ya tiene un número natural, como la línea de un pedido, usaría ese número con una restricción.

**Rúbrica**

- Pregunta si dos peticiones iguales pueden ser reales las dos
- Guarda la clave en la misma transacción que el cambio
- Compara lo que recibe el cliente la segunda vez en cada solución
- Rechaza la misma clave con otro cuerpo, o dice cuánto tiempo se guarda la clave

**Lecciones:** [Reintentos seguros](../../../modules/m04/safe-retries/README.es.md), [Reglas en la base de datos](../../../modules/m03/rules-in-the-database/README.es.md)

## Pregunta 11

**Una lista crece cada día. Compara páginas por número, con `OFFSET`, y páginas que continúan desde el último elemento. ¿Cuál eliges?**

Con `OFFSET`, el cliente pide la página 5, y la base de datos lee y descarta todo lo anterior. Una página lejos del principio cuesta más, y cuando una línea nueva entra arriba, todas las líneas se mueven un lugar, así que el cliente ve el último elemento de una página otra vez al principio de la siguiente.

De la otra manera, llamada keyset, el cliente envía el último elemento que vio, y la consulta pide lo que viene después: `WHERE id < 120 ORDER BY id DESC LIMIT 50`. Con un índice en esa columna, una página lejana cuesta casi lo mismo que la primera, y las líneas nuevas no mueven nada. El orden necesita una columna única, o dos líneas con el mismo valor se podrían perder entre páginas.

Pierdo el salto a la página 37 y el total de páginas. Para el historial de unas existencias elijo keyset, porque la gente vuelve atrás en el tiempo paso a paso. Para una tabla administrativa pequeña que casi no cambia, los números de página sirven y son más simples.

**Rúbrica**

- Explica una línea repetida o perdida cuando la lista cambia entre páginas
- Explica por qué una página lejos del principio cuesta más con un desplazamiento
- Pide un orden sin empates, y un índice para él
- Dice qué se pierde y cuándo bastan los números de página

**Lecciones:** [Listas e informes](../../../modules/m04/lists-and-reports/README.es.md), [Índices con evidencia](../../../modules/m03/indexes-with-evidence/README.es.md)

## Pregunta 12

**Un informe que tardaba un segundo ahora tarda veinte. Cuéntame qué haces antes de crear un índice.**

Primero compruebo que la consulta es de verdad la parte lenta, y que es lenta siempre. El log tiene la duración de cada petición, así que puedo ver cuándo empezó y si otras rutas también se volvieron lentas. Si todo está lento, o si es lento solo a algunas horas, busco un bloqueo o una máquina ocupada antes de mirar la consulta.

Después ejecuto la consulta con `EXPLAIN (ANALYZE, BUFFERS)`, en una copia con tantas filas como la real, porque con diez filas el plan es otro. Busco el paso que lee muchas más filas de las que devuelve. Muchas veces la reparación está en la consulta: lee dos años para mostrar un mes.

Si una condición selectiva lee toda la tabla, creo el índice en la copia, mido otra vez y guardo los dos planes en el pull request. Un índice ocupa espacio, y cada inserción lo paga. Si el informe se ejecuta una vez al mes, veinte segundos hasta pueden ser aceptables, y yo preguntaría.

**Rúbrica**

- Confirma con evidencia qué parte es lenta, y desde cuándo
- Lee un plan real con un número realista de filas
- Considera un bloqueo o un cambio en la consulta antes del índice
- Mide otra vez y nombra lo que cuesta el índice

**Lecciones:** [Índices con evidencia](../../../modules/m03/indexes-with-evidence/README.es.md), [Diagnosticar un fallo](../../../modules/m08/diagnosing-a-failure/README.es.md)

## Pregunta 13

**¿Cómo sabes si un cambio en una API rompe a sus clientes, y cómo entregas uno que sí los rompe?**

Imagino un cliente que se escribió el mes pasado y no va a cambiar. Lo que envía hoy se debe seguir aceptando, y lo que lee hoy debe seguir allí, con el mismo significado. Así que un campo opcional nuevo o una operación nueva es compatible. Quitar o renombrar un campo, hacer obligatorio un campo o bajar un límite no lo es.

Una herramienta puede comparar el contrato antiguo con el nuevo en el pipeline. Pero compara la forma. Si `expires_in` pasa de segundos a minutos, el tipo es el mismo y todos los clientes se rompen en silencio. Para el significado necesito una persona que lea la diferencia.

Cuando debo romper algo, primero pregunto si puedo añadir en lugar de cambiar: un campo nuevo junto al antiguo. Si no, el comportamiento nuevo va a una dirección nueva, como `/v2`, y la antigua continúa con una fecha para su fin, y mido quién la usa todavía. Con un único cliente en el mismo repositorio, simplemente cambiaría los dos juntos.

**Rúbrica**

- Razona a partir de un cliente antiguo que no va a cambiar
- Da un cambio compatible y uno que rompe
- Dice que un cambio de significado escapa a una herramienta
- Tiene una manera de entregarlo: añadir al lado, versión nueva, fecha y medida del uso

**Lecciones:** [Contrato y compatibilidad](../../../modules/m02/contract-and-compatibility/README.es.md), [Probar el contrato](../../../modules/m06/testing-the-contract/README.es.md)

## Pregunta 14

**¿Qué escribes en el log de un servicio de backend, y qué no escribes nunca?**

Empiezo por la pregunta que alguien va a hacer: "me falló a las diez, ¿por qué?". Para eso quiero una línea por cada petición, en un formato que un programa pueda leer, con la hora, el método, la ruta, el estado, la duración y un número que identifica la petición. El cliente recibe el mismo número, así que una queja lleva a una línea. Cuando algo falla por dentro, una segunda línea tiene el tipo del error y el lugar, con el mismo número.

Nunca escribo contraseñas, tokens, el cuerpo de una petición ni un encabezado de autorización. También evito nombres, correos y la dirección con sus valores, porque una búsqueda o un código puede ser personal. Escribo el patrón de la ruta y el número del usuario.

Hay un precio: algunas preguntas no tienen respuesta en el log, como qué producto se rechazó. Añado un campo cuando una pregunta real lo necesita. Y 409 no es un error para mí, o pronto nadie mira los errores.

**Rúbrica**

- Parte de las preguntas que el log debe responder
- Usa un número de la petición que el cliente también recibe
- Deja fuera secretos y datos personales, también en la dirección
- Admite lo que el log no responde, o separa rechazos de errores

**Lecciones:** [Logs que responden preguntas](../../../modules/m08/logs-that-answer-questions/README.es.md), [Secretos del servicio](../../../modules/m05/secrets-of-the-service/README.es.md)

## Pregunta 15

**La misma imagen corre en tu máquina y en la tienda. ¿Cómo manejas lo que es distinto, y qué pasa cuando alguien olvida una configuración?**

La imagen tiene el código y nada sobre el lugar. Lo que cambia, como la dirección de la base de datos, viene de fuera cuando arranca el contenedor. Así, lo que probé es exactamente lo que entrego, y ninguna contraseña está dentro de algo que se copia a un registro.

Leo toda la configuración en un solo lugar, en el arranque, y la compruebo allí. Si la dirección falta o tiene un formato incorrecto, el servicio se detiene con un mensaje que nombra la variable y nunca muestra su valor.

El valor por defecto merece cuidado, porque es lo que ocurre cuando alguien olvida. En mi proyecto el lado estricto es el valor por defecto: la contraseña pública de práctica solo funciona cuando alguien escribe que ese es el entorno de práctica. Si la tienda olvida la configuración, sigue protegida y se niega a arrancar. El valor contrario abriría la tienda en silencio.

Para el secreto, prefiero un archivo o un gestor de secretos a una variable, porque las variables aparecen en más lugares. Eso depende de la plataforma.

**Rúbrica**

- Mantiene una sola imagen, y trae de fuera lo que cambia
- Comprueba en el arranque, y nombra la variable sin su valor
- Elige el valor por defecto por lo que ocurre cuando alguien olvida
- Deja el secreto fuera de la imagen y dice dónde vive

**Lecciones:** [Configuración por entorno](../../../modules/m07/configuration-per-environment/README.es.md), [Una imagen para Stockhouse](../../../modules/m07/an-image-for-stockhouse/README.es.md), [Secretos del servicio](../../../modules/m05/secrets-of-the-service/README.es.md)

## Pregunta 16

**¿Qué ganas al separar rutas, reglas y acceso a la base de datos, y cuándo es demasiada esta separación?**

Gano un lugar para cada tipo de cambio. La ruta conoce HTTP: lee la petición y da la respuesta. La regla conoce el negocio y recibe valores simples, así que pruebo "las unidades reservadas no se pueden vender" en milisegundos, sin servidor. La parte de la base de datos conoce la transacción y los bloqueos. Cuando aparece una segunda puerta, como un comando o una importación, llama a la misma función, y la regla no se copia.

Lo que lo hace real es una dirección: las reglas no importan ni el framework web ni la base de datos. Lo compruebo con una prueba pequeña que lee los imports, porque una carpeta con un nombre bonito no detiene a nadie.

Es demasiado cuando una capa solo repite la de abajo. En mi proyecto una consulta simple no tiene regla, así que la ruta llama a la función que lee, y no hay nada más en medio. Para un script de cincuenta líneas, no separaría nada. Añado una capa cuando quita un dolor real, y anoto el motivo.

**Rúbrica**

- Dice qué conoce cada parte, con un ejemplo
- Relaciona la separación con una ganancia concreta, como una prueba rápida o una segunda puerta
- Nombra la dirección de las dependencias y una manera de comprobarla
- Reconoce una capa que solo repite otra

**Lecciones:** [Capas y dependencias](../../../modules/m02/layers-and-dependencies/README.es.md), [Reglas de negocio en un solo lugar](../../../modules/m04/business-rules-in-one-place/README.es.md), [Elegir entre alternativas](../../../modules/m02/choosing-between-options/README.es.md)

## Pregunta 17

**Una versión nueva tiene un defecto en producción. ¿Cómo decides entre volver atrás y seguir adelante con una corrección?**

Primero pregunto cuánto cuesta ahora, y a quién. Si la gente no puede vender, quiero el paso seguro más rápido, y busco la causa después. Volver a la imagen anterior suele ser ese paso, porque ya se probó y estaba activa ayer.

La pregunta que decide es la de los datos. La versión antigua debe poder leer lo que escribió la nueva. Si la entrega solo añadió una columna opcional, el código antiguo la ignora. Si ya escribió filas con un estado que el código antiguo no conoce, volver cambia un defecto por otro. Deshacer la migración es la última opción, ya que puede borrar lo que los clientes hicieron después de la entrega.

Así que sigo adelante cuando el camino de vuelta está cerrado, cuando el defecto es pequeño, o cuando la causa es clara y la corrección es una línea con una prueba.

Lo que de verdad quiero es decidir esto antes de la entrega: cada migración funciona con dos versiones, los valores nuevos se leen antes de que alguien los escriba, y la vuelta se ensayó.

**Rúbrica**

- Empieza por el daño de ahora, y separa contenerlo de encontrar la causa
- Pregunta si la versión antigua puede leer lo que escribió la nueva
- Trata deshacer la migración como una posible pérdida de datos
- Prepara el camino de vuelta antes de la entrega

**Lecciones:** [Volver a una versión anterior](../../../modules/m07/going-back/README.es.md), [Cambiar una tabla en uso](../../../modules/m03/changing-a-table-in-use/README.es.md), [Del commit a la versión](../../../modules/m07/from-commit-to-version/README.es.md)

## Pregunta 18

**Alguien propone una cola entre la API y las existencias, "para escalar". ¿Cómo lo evalúas?**

Pregunto qué problema tenemos hoy. Con una llamada síncrona, quien vende sabe en el mismo segundo si la venta se aceptó, y una transacción protege el saldo. Esa respuesta es un requisito aquí: el cliente está en el mostrador. Con una cola, la API solo puede decir "recibido", y el rechazo llega después, cuando el cliente ya se fue.

La cola también trae un trabajo que nadie ve en el diagrama: mensajes que llegan dos veces o fuera de orden, un consumidor que se detuvo, un lugar para los que siempre fallan, y una cosa más que vigilar.

La usaría para lo que no necesita respuesta ahora: enviar un correo, actualizar un informe, avisar a otro sistema. Allí protege la venta del fallo de otra parte, y yo guardaría el mensaje en la misma transacción que la venta, para que uno no exista sin la otra.

Antes de decidir, mediría cuántas ventas por segundo tenemos y cuántas soporta un servidor. Si el número está cerca, reabro la discusión.

**Rúbrica**

- Pide el problema de hoy y un número antes de la solución
- Dice qué pierde la persona cuando la respuesta llega después
- Enumera los fallos nuevos: repetido, fuera de orden, detenido, que siempre falla
- Encuentra un lugar donde la cola es la buena elección

**Lecciones:** [Elegir entre alternativas](../../../modules/m02/choosing-between-options/README.es.md), [Transferencias y transacciones](../../../modules/m04/transfers-and-transactions/README.es.md), [Alcance y lo que queda fuera](../../../modules/m01/scope-and-non-goals/README.es.md)

## Pregunta 19

**¿Cómo decides qué queda fuera de la primera versión de un producto, y cómo defiendes esa decisión?**

Empiezo por la pérdida que hizo que alguien nos llamara. En un proyecto de existencias, dos personas habían vendido las mismas cajas, así que la primera versión debía rechazar una venta mayor que las existencias. Todo lo demás se compara con eso: si esto falta el primer día, ¿la pérdida continúa?

Algunas cosas parecen opcionales y no lo son. Nadie pidió un historial de cada cambio, pero sin él nadie explicaría un número incorrecto, y no se puede añadir para el pasado. Dejo dentro lo que es caro o imposible de añadir después, y saco lo que puede entrar sin cambiar el resto.

Lo defiendo por escrito, con tres columnas: qué queda fuera, por qué, y qué señal nos hace mirar otra vez. También digo qué hace la gente mientras tanto, porque "después" sin una manera de trabajar hoy es solo un problema que les pasé. Si el cliente dice que me equivoqué en el orden, cambio el orden, y no la fecha en silencio.

**Rúbrica**

- Compara cada elemento con la pérdida principal del cliente
- Deja dentro lo que no se puede añadir después, aunque nadie lo haya pedido
- Escribe el motivo y la señal para mirar otra vez
- Dice qué hace la gente mientras tanto, y acepta que el cliente cambie el orden

**Lecciones:** [Alcance y lo que queda fuera](../../../modules/m01/scope-and-non-goals/README.es.md), [Porciones verticales](../../../modules/m01/vertical-slices/README.es.md), [Estimar y replanificar](../../../modules/m01/estimating-and-replanning/README.es.md), [Cerrar la versión 1.0.0](../../../modules/m08/closing-version-one/README.es.md)

## Pregunta 20

**Un servicio pequeño empieza a recibir usuarios reales, y solo puedes crear tres alertas. ¿Cuáles eliges?**

Una alerta interrumpe a una persona, así que solo acepto una cuando alguien sale perjudicado y quien la recibe puede hacer algo ahora. Empiezo por lo que siente quien vende.

La primera: una venta está fallando. Cuento las respuestas 5xx en las rutas que escriben, como parte de todas las peticiones, durante cinco minutos. Un 409 es una regla que funcionó, así que queda fuera.

La segunda: el servicio no responde desde fuera. El log no me puede decir eso, porque un servicio que se detuvo no escribe nada.

La tercera es sobre los datos: una vez al día, una consulta compara cada saldo con la suma de sus movimientos. Una diferencia quiere decir que algo escribió fuera del camino que conocemos.

Rechazo "el procesador está al 80%". Ayuda en un diagnóstico, en una página que yo abro, pero por sí solo no dice que alguien perdió algo. Los límites dependen de las horas de la tienda y de quién responde. Después de un mes miro otra vez: una alerta que no llevó a nadie a actuar se cambia o se quita.

**Rúbrica**

- Acepta una alerta solo cuando alguien sale perjudicado y una persona puede actuar ahora
- Vigila el servicio desde fuera, porque un servicio detenido no escribe log
- Separa una regla que rechaza de un fallo
- Rechaza una alerta solo sobre la máquina, y revisa las que existen

**Lecciones:** [Logs que responden preguntas](../../../modules/m08/logs-that-answer-questions/README.es.md), [Diagnosticar un fallo](../../../modules/m08/diagnosing-a-failure/README.es.md), [Saldo e historial](../../../modules/m03/balance-and-history/README.es.md)

## Pregunta 21

**La página de saldos es lenta en las horas de más trabajo, y alguien quiere una caché delante. ¿Qué preguntas antes de decir que sí?**

Mi primera pregunta es por qué es lenta, porque una caché esconde la causa. En las horas de más trabajo sospecho de una espera y no de un cálculo: un bloqueo, o ninguna conexión libre. Miro la duración en los logs y qué está esperando la base de datos. Si una consulta lee demasiadas filas, una consulta mejor o un índice lo resuelve.

La segunda pregunta es qué tan viejo puede ser el número. Para una página que ayuda a decidir qué comprar, un minuto está bien. Para la venta no: la decisión debe leer la fila real. Así que una caché nunca entra en el camino que escribe.

La tercera es quién quita el valor antiguo. Un tiempo de vida corto es simple, con un error pequeño. Borrar la entrada en cada venta parece exacto, y falla cuando el servicio se detiene entre el commit y el borrado.

Si medimos, la consulta ya es buena y la página puede tener un minuto de retraso, digo que sí, con ese límite escrito y una manera de apagarla.

**Rúbrica**

- Busca la causa con una medición antes de aceptar
- Pregunta qué tan viejo puede ser el número, para cada uso
- Deja la caché fuera de la decisión que escribe
- Dice cómo sale el valor antiguo, y qué puede salir mal

**Lecciones:** [Saldo e historial](../../../modules/m03/balance-and-history/README.es.md), [Índices con evidencia](../../../modules/m03/indexes-with-evidence/README.es.md), [Elegir entre alternativas](../../../modules/m02/choosing-between-options/README.es.md)

## Pregunta 22

**Una prueba falla una vez de cada veinte ejecuciones, y el equipo ejecuta el pipeline otra vez hasta que queda en verde. ¿Qué haces?**

Lo trato como información. O la prueba depende de algo que no controla, o el servicio tiene un defecto que aparece solo en algún orden. Repetir hasta que quede en verde enseña a todos a ignorarlo.

Primero la hago fallar a propósito: ejecuto solo esa prueba muchas veces, después con sus vecinas. Luego busco qué decide el resultado. Los sospechosos de siempre son datos que dejó otra prueba, una pausa que adivina un tiempo, una fecha cerca de la medianoche, o dos peticiones que a veces se encuentran.

En mi proyecto, una prueba de veinte entregas detectaba la falta de un bloqueo solo cuando los hilos se encontraban. La reparación fue dejar que la prueba decida el orden: retiene la fila, espera hasta que la base de datos dice que alguien está bloqueado, y solo entonces continúa.

Si no puedo repararla hoy, la quito del camino de los demás con una issue, una persona responsable y una fecha, y digo qué riesgo queda sin prueba hasta entonces. Borrarla, o añadir repeticiones automáticas, solo esconde la pregunta.

**Rúbrica**

- Considera que el defecto puede estar en el servicio y no en la prueba
- Reproduce el fallo y busca qué decide el resultado
- Hace que la prueba controle el orden, los datos o el tiempo
- Tiene un plan para hoy que no esconde el riesgo

**Lecciones:** [Probar peticiones simultáneas](../../../modules/m06/testing-simultaneous-requests/README.es.md), [Evaluar la suite](../../../modules/m06/judging-the-suite/README.es.md), [El pipeline del proyecto](../../../modules/m07/the-project-pipeline/README.es.md)

## Pregunta 23

**Una revisión de seguridad de un servicio pequeño te da quince hallazgos, y tienes una semana. ¿Cómo los ordenas?**

Reescribo cada hallazgo como una frase con una persona dentro: quién podría hacer qué, y qué perderíamos. Varios suelen convertirse en uno, como cuatro rutas sin inicio de sesión.

Después ordeno por tres cosas: el daño, qué tan fácil es, y quién puede llegar a eso hoy. Una operación abierta a cualquiera en la red va primero, antes que una política de contraseñas perfecta. El lugar cuenta tanto como el defecto. El tráfico sin cifrar puede esperar mientras el servicio responde solo en mi máquina, y se convierte en el primer punto en la víspera de salir de ella.

También miro qué resuelve un cambio. Pedir inicio de sesión en todo el enrutador cierra las abiertas y la que alguien añadirá el mes que viene. Añado una prueba que intenta cada operación, para que el hallazgo no vuelva.

Al final de la semana algunos puntos siguen abiertos. Escribo cada uno con lo que ocurre hoy y antes de qué evento se debe resolver, y alguien del negocio lo acepta conmigo.

**Rúbrica**

- Convierte cada hallazgo en una persona, una acción y una pérdida
- Ordena por daño, facilidad y quién llega hoy
- Prefiere un cambio que cierra una clase entera, con una prueba
- Escribe lo que queda abierto, hasta cuándo, y quién lo acepta

**Lecciones:** [Revisión básica de seguridad](../../../modules/m05/basic-security-review/README.es.md), [Quién puede hacer qué](../../../modules/m05/who-may-do-what/README.es.md), [Revisión con rúbrica](../../../modules/m08/review-with-a-rubric/README.es.md)

## Pregunta 24

**¿Cuándo dividirías un servicio en dos, y qué pierdes el día que lo haces?**

Dividiría por un motivo que puedo nombrar: dos equipos que se bloquean las entregas, una parte con una carga muy distinta, o una parte que debe continuar cuando la otra se detiene. "El código es un desorden" no es uno de ellos, porque el desorden tendría entonces una red en medio.

Lo primero que pierdo es la transacción. Hoy una reserva entregada y su venta cambian juntas. Con las reservas en un servicio y las existencias en otro, uno puede funcionar y el otro fallar, y debo escribir qué pasa entonces: repetir con seguridad o compensar. También pierdo la consulta simple que une dos tablas, y gano dos entregas y un contrato entre ellos.

Así que el primer paso es dentro del mismo servicio: módulos claros, una dirección para los imports, y ningún módulo que lea las tablas del otro. Si esa frontera queda tranquila, cortar allí es barato.

Para una tienda con dos almacenes y un equipo, me quedaría con un servicio, y anotaría qué me haría mirar otra vez.

**Rúbrica**

- Da un motivo concreto para dividir, y rechaza uno débil
- Nombra la transacción como la primera pérdida, con un ejemplo
- Prueba primero la frontera dentro de un servicio
- Decide para el caso presente y dice qué reabriría la decisión

**Lecciones:** [Capas y dependencias](../../../modules/m02/layers-and-dependencies/README.es.md), [Nombrar el dominio](../../../modules/m02/naming-the-domain/README.es.md), [Registros de decisiones](../../../modules/m02/decision-records/README.es.md), [Transferencias y transacciones](../../../modules/m04/transfers-and-transactions/README.es.md)

---

[Guía](../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../interviews/questions/README.es.md)
