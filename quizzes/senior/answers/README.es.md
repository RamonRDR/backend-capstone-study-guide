# Quiz Senior: respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Pregunta 1

**Respuesta:** B. Solo en la lista, si Marina acepta un número viejo, mientras la venta sigue leyendo la fila bloqueada.

Mostrar y decidir son usos distintos. Una lista ya es vieja cuando alguien la lee, así que 30 segundos pueden ser un precio justo, y esa es una pregunta para el cliente. La decisión de vender necesita el número de ahora, bajo el bloqueo. Borrar la memoria después de una venta solo alcanza a la copia que vendió, y las otras tres conservan el número viejo. El `CHECK` ve el saldo y no las unidades apartadas, así que dejaría salir lámparas prometidas. Antes de todo esto, mide si la lista es lo que pesa sobre la base de datos.

**Lecciones:** [Peticiones simultáneas](../../../modules/m04/simultaneous-requests/README.es.md), [Elegir entre alternativas](../../../modules/m02/choosing-between-options/README.es.md)

## Pregunta 2

**Respuesta:** Falso

`NOT VALID` solo omite la comprobación de las filas que ya existen. Desde ese momento, cada `INSERT` y cada `UPDATE` debe obedecer la regla, incluso un `UPDATE` que toca una fila vieja incorrecta por otro motivo. Esto permite un cambio por pasos: primero proteger lo que llega, después reparar las filas viejas con calma y, al final, ejecutar `VALIDATE CONSTRAINT`, que lee la tabla sin detener las escrituras. El aviso para el equipo es que una fila vieja puede empezar a rechazar una edición que ayer funcionaba.

**Lecciones:** [Cambiar una tabla en uso](../../../modules/m03/changing-a-table-in-use/README.es.md), [Reglas en la base de datos](../../../modules/m03/rules-in-the-database/README.es.md)

## Pregunta 3

**Respuesta:** `5`

Cuando la fila queda libre, PostgreSQL lee su versión más nueva, comprueba el `WHERE` de nuevo y calcula con 15, no con los 25 que existían cuando la sentencia empezó. Así que nada se pierde, y con 5 restantes una tercera venta no cambiaría ninguna fila. La respuesta 15 sería la actualización perdida, que ocurre cuando el programa lee el número, calcula afuera y escribe el resultado. Esta forma corta protege un número en una fila. Cuando la decisión también necesita las reservas, un bloqueo antes de las lecturas dice lo mismo con más libertad.

**Lecciones:** [Peticiones simultáneas](../../../modules/m04/simultaneous-requests/README.es.md), [Probar peticiones simultáneas](../../../modules/m06/testing-simultaneous-requests/README.es.md)

## Pregunta 4

**Respuesta:** D. Conservar la fila y su `id`, y reemplazar el `username` por uno neutro, como `former-7`.

El historial guarda un número, y el nombre vive en un solo lugar, así que un cambio lo quita de todas las listas. Borrar con todo lo que apunta a la fila destruye el historial, y los saldos pierden su explicación. Con `NULL`, o con un solo usuario para todos, el nombre desaparece, pero nadie distingue los movimientos de dos personas. Recuerda los otros lugares: las copias de la base de datos todavía tienen el nombre viejo hasta que se desechen. Y si un nombre neutro basta es una pregunta para quien responde por la privacidad en la empresa, no para el código.

**Lecciones:** [Registrar quién lo hizo](../../../modules/m05/who-did-it/README.es.md), [Saldo e historial](../../../modules/m03/balance-and-history/README.es.md)

## Pregunta 5

**Respuesta:** A. Cuánto duran los bloqueos, y qué peticiones esperan mientras tanto.

Cinco filas prueban lo que la migración hace con los datos, y no dicen nada del tiempo. El `ALTER TABLE` que crea la columna toma un bloqueo fuerte y, en la misma transacción, lo conserva hasta que se escribe la última de los 3 millones de filas, así que las ventas esperan. Mídelo en una copia de tamaño realista. Si tarda demasiado, crea la columna en un paso, llénala en grupos pequeños con una confirmación en cada uno, y solo entonces hazla obligatoria. Los valores y los tipos son lo que las pruebas pequeñas ven bien, y un solo `UPDATE` nunca queda a medias.

**Lecciones:** [Probar migraciones](../../../modules/m06/testing-migrations/README.es.md), [Cuándo migrar](../../../modules/m07/when-to-migrate/README.es.md)

## Pregunta 6

**Respuesta:** C. Que la imagen publicada arranca, porque nadie ejecutó nunca exactamente esa.

Los hashes prueban los paquetes, y el commit prueba el código. Pero la segunda construcción es otro objeto: los archivos reciben otras horas, así que su digest normalmente es distinto, y un disco lleno o un paso cambiado de ese job solo aparecería en la tienda. La probabilidad es pequeña, y cerrar ese hueco es barato: publica la imagen que se probó, identificada por su digest, o arranca exactamente la imagen que se va a publicar. El `release.yml` de Stockhouse hace lo segundo: arranca la imagen que va a publicar, antes del push.

**Lecciones:** [Del commit a la versión](../../../modules/m07/from-commit-to-version/README.es.md), [Una imagen para Stockhouse](../../../modules/m07/an-image-for-stockhouse/README.es.md)

## Pregunta 7

**Respuesta:** B. Escribir el mensaje en una tabla junto con la venta, y que otro proceso lo envíe hasta que funcione.

La venta y su mensaje entran en una sola transacción, así que no hay venta sin un mensaje en espera. Quien envía puede detenerse entre enviar y marcarlo como enviado, y entonces envía de nuevo: el número hace que la repetición sea inofensiva. Dentro de la transacción, las lámparas quedan bloqueadas durante la llamada, y una venta deshecha no puede recoger un mensaje que ya salió. Después de la confirmación, o en un hilo, un proceso que se detiene en el mal momento olvida el mensaje, y nada recuerda que faltó. El precio es un proceso más, un pequeño retraso y alguien que vigile los mensajes que nunca salen.

**Lecciones:** [Transferencias y transacciones](../../../modules/m04/transfers-and-transactions/README.es.md), [Reintentos seguros](../../../modules/m04/safe-retries/README.es.md)

## Pregunta 8

**Respuesta:** D. Contar por cuenta y por origen en un lugar común, con esperas que crecen y terminan.

Una sola cuenta para las tres copias es la cuenta real. Mirar la cuenta de usuario y el origen detecta tanto a una persona que prueba muchas contraseñas como a un lugar que prueba muchos nombres, y una espera que termina no se convierte en un arma. Una cuenta que se cierra hasta que gerencia actúe la puede cerrar cualquiera que sepa el nombre `ana`. Una memoria en cada copia da el triple de intentos y olvida todo al reiniciar. Un inicio de sesión de cinco segundos castiga a todos, y unos pocos intentos juntos ocupan el procesador de todo el servicio. Un segundo factor vendría después, primero para gerencia.

**Lecciones:** [Revisión básica de seguridad](../../../modules/m05/basic-security-review/README.es.md)

## Pregunta 9

**Respuesta:** C. Una copia cada 30 minutos en otra máquina, y una restauración ya ensayada y cronometrada.

Su frase tiene dos límites: cuánto trabajo se puede perder y, detrás de eso, cuánto puede esperar la tienda. Copias cada 30 minutos pierden como máximo cerca de media hora, otra máquina sobrevive a la que se rompió, y el ensayo cronometrado dice cuándo vuelve la tienda. Una copia nocturna pierde toda la mañana. Una copia en el mismo disco se rompe con él, y una alerta no cambia eso. El segundo servidor ayuda cuando una máquina se detiene, pero también repite al instante un `DELETE` equivocado, así que no reemplaza las copias. Muéstrale a Marina el tiempo medido, porque ella puede responder que es demasiado.

**Lecciones:** [Escribir requisitos](../../../modules/m01/requirements/README.es.md), [Documentación para la próxima persona](../../../modules/m08/documentation-for-the-next-person/README.es.md)

## Pregunta 10

**Respuesta:** `6`

PostgreSQL toma el siguiente número antes de descubrir el conflicto, y un número que se tomó nunca vuelve, ni siquiera cuando la transacción se deshace. Las dos filas rechazadas gastaron 4 y 5. Devolver los números obligaría a cada inserción a esperar el fin de la transacción anterior. Así que un `id` identifica una fila y no dice nada más: no cuenta los productos, un hueco no es una fila borrada, y no sirve como número de una factura que no puede tener huecos.

**Lecciones:** [Del dominio a las tablas](../../../modules/m03/from-domain-to-tables/README.es.md), [La primera porción completa](../../../modules/m04/first-complete-slice/README.es.md)

## Pregunta 11

**Respuesta:** B. Una transferencia rechazada puede conservar la mitad ya escrita, porque ninguna excepción la deshace.

En Stockhouse, una excepción que cruza la transacción es lo que deshace todo. Aquí se detiene adentro, y la transacción confirma. Una transferencia de 10 lámparas de Sur, que no tiene ninguna, a Norte escribe primero en Norte, porque el orden es alfabético, y después Sur rechaza: Norte termina con 10 lámparas salidas de la nada. Hay un segundo efecto: después de una compra nueva, una repetición con la misma clave todavía recibiría el rechazo viejo. La tabla sí crece, pero eso es solo un costo. La clave única todavía hace esperar a la segunda petición, y los bloqueos terminan en la confirmación.

**Lecciones:** [Reintentos seguros](../../../modules/m04/safe-retries/README.es.md), [Transferencias y transacciones](../../../modules/m04/transfers-and-transactions/README.es.md)

## Pregunta 12

**Respuesta:** A. La versión que cada copia dice en `GET /health`, preguntada una por una.

Una de cada tres, con tres copias, apunta a una copia que es distinta, y una operación que no existe allí da exactamente un 404. Preguntar directamente a cada copia lo confirma en segundos: una de ellas probablemente todavía dice 1.0. Las tres usan la misma base de datos, así que una migración incorrecta fallaría en todas. Un plan lento da una respuesta lenta, no un 404. Y una copia vieja también está lista, porque sus tablas existen, así que `/ready` dice que sí todas las veces. Después mira por qué esa copia se quedó atrás, o la próxima entrega lo repetirá.

**Lecciones:** [Diagnosticar un fallo](../../../modules/m08/diagnosing-a-failure/README.es.md), [Ejecutar el primer hito](../../../modules/m00/running-the-first-milestone/README.es.md)

---

[Guía](../../../docs/localized/README.es.md) · [Volver a los enunciados](../../../quizzes/senior/README.es.md)
