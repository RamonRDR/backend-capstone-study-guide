# M01: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Hacer las preguntas correctas

1. Si escribiste las mismas dudas que la respuesta de M00, todas pasan la prueba, algunas por poco. "¿Puede abrir un tercer almacén?" parece pequeña, pero decide si los almacenes son datos que alguien añade o dos nombres fijos en el código.

2. Una forma de reescribirlas:

- "¿Qué pasa en la tienda si el sistema se detiene una hora?" La respuesta sobre un día entero probablemente llegue sola.
- "¿Cuánto tiempo suelen quedar apartados los productos?"
- "¿Qué quieres decidir cuando mires los gráficos?"
- "¿Quién puede corregir un número equivocado?"

3. Las respuestas de Marina. El resto de la guía las usa, así que copia también las que no preguntaste:

| Pregunta | Respuesta |
|---|---|
| ¿Puede abrir un tercer almacén? | Sí, quizá el próximo año. |
| ¿Las hojas de cálculo desaparecen? | Sí. El primer día contamos todo y escribimos el resultado. |
| ¿Qué debe ver el segundo vendedor? | Que no hay suficiente, y cuántas unidades quedan. |
| ¿Necesitas ver las cajas "en camino"? | No. Basta con que salgan de un lado y entren en el otro. |
| ¿Cuánto tiempo quedan apartados los productos? | Normalmente dos días. Un vendedor los libera a mano. |
| ¿Quién puede corregir los números? | Solo gerentes. Un vendedor no necesita ver quién corrigió. |
| ¿Qué quieres decidir con los gráficos? | Qué comprar. Una lista bastaría. |
| ¿Qué pasa si el sistema se detiene una hora? | Anotamos en papel y lo escribimos después. Un día entero sería un problema. |
| ¿Qué fecha importa? | El primero de marzo, antes de la temporada alta. |

Una buena lista de preguntas tiene pocos elementos, ninguna palabra técnica, un tema en cada una y al menos una que pueda cancelar una parte del trabajo. Aquí, la pregunta sobre los gráficos hizo eso.

[Volver a la lección](../asking-the-right-questions/README.es.md)

## Escribir requisitos

1. (a) Ningún servicio puede prometerlo, y Marina no lo necesita: una hora en papel es aceptable. Lo que queda de la preocupación se convierte en Q4, abajo. (b) ¿Rápido para quién? Nadie se quejó, así que quítala hasta que alguien espere. (c) Es una solución. Quítala de aquí. (d) "Fácil" no se puede comprobar. Se convierte en Q3, abajo.

2. Qué hace el servicio:

| ID | Requisito | De la frase |
|---|---|---|
| R1 | Registrar productos y almacenes, con un código que nunca se repite | 1 |
| R2 | Decir cuántas unidades de cada producto hay en cada almacén | 2 |
| R3 | Registrar entradas y salidas, y no dejar nunca que un saldo baje de cero | 3 |
| R4 | Mover unidades entre almacenes: cambian los dos lados, o no cambia ninguno | 4 |
| R5 | Apartar unidades para un cliente, y liberarlas o entregarlas después | 5 |
| R6 | Dejar que solo gerentes corrijan un saldo, y registrar quién lo hizo | 6 |
| R7 | Explicar cada saldo con su historial | 3 y 6 |

Es fácil no ver R7. Marina no pidió un historial. Preguntó quién corrigió un número y contó la historia de un número equivocado, y nada de eso se puede explicar después si el servicio guarda solo el número actual.

3. Qué tan bien lo hace. Las dos situaciones son Q2 y Q4. Q2 y Q3 vinieron del equipo, no de una frase, así que cuéntale a Marina sobre ellos:

| ID | Requisito | Cómo se comprueba |
|---|---|---|
| Q1 | Con 20 salidas simultáneas de 1 unidad y 5 unidades en existencia, exactamente 5 se aceptan | Una prueba automatizada |
| Q2 | Una petición repetida cambia el inventario una sola vez | Una prueba automatizada |
| Q3 | Alguien nuevo inicia el servicio en 15 minutos con el README | Una persona que nunca vio el proyecto lo intenta |
| Q4 | Después de una parada de la base de datos, el servicio vuelve a funcionar sin reiniciarlo | Una prueba automatizada |

Tus palabras pueden ser distintas. Una buena lista tiene un ID y un origen en cada línea, una idea por línea, una comprobación para cada calidad, ninguna tecnología y nada que las respuestas de Marina contradigan.

[Volver a la lección](../requirements/README.es.md)

## Criterios de aceptación

1. Las tres líneas que faltan:

| Antes | Acción | Esperado |
|---|---|---|
| Norte tiene 25 lámparas, 20 de ellas apartadas | Retirar 10 | Rechazado, y la respuesta dice que 5 están disponibles |
| Cualquier número | Retirar 0 o -5 | Rechazado, porque la cantidad debe ser al menos 1 |
| Norte tiene 5 lámparas | 20 vendedores retiran 1 al mismo tiempo | 5 aceptados y 15 rechazados. Norte tiene 0 |

La primera línea muestra que el número en el estante y el número que se puede vender son dos cosas distintas. Una salida de -5 sería una entrada disfrazada, así que se rechaza en lugar de corregirse en silencio.

2. Una respuesta posible. "Como vendedor, quiero mover cajas entre almacenes, para que los dos números sean correctos cuando salga el camión."

| Antes | Acción | Esperado |
|---|---|---|
| Norte tiene 25 lámparas y Sur tiene 0 | Mover 10 a Sur | Aceptado. Norte tiene 15 y Sur tiene 10, y cada uno tiene una línea nueva en su historial |
| Lo mismo | Mover 25 a Sur | Aceptado. Norte tiene 0 y Sur tiene 25 |
| Lo mismo | Mover 26 a Sur | Rechazado, y la respuesta dice que 25 están disponibles. Ningún lado cambia |
| Lo mismo | Mover 10 a un almacén que no existe | Rechazado, y la respuesta dice que no se encontró el almacén. Norte sigue con 25 |

Una buena respuesta tiene los dos almacenes en cada resultado, al menos un límite exacto, dos rechazos que dicen qué lee la persona y qué sigue igual, y ninguna palabra sobre tablas o direcciones.

3. La línea del 26. Si terminara en "Rechazado", pasaría un servicio que responde "no" y aun así cambia el saldo o escribe una línea en el historial.

[Volver a la lección](../acceptance-criteria/README.es.md)

## Alcance y lo que queda fuera

1. Una tabla posible:

| Qué | Por qué | Cuándo volver a mirarlo |
|---|---|---|
| Aplicación y gráficos | La decisión que hay detrás es qué comprar, y una lista la responde | Después del primer mes de uso |
| Cajas "en camino" | Marina no lo necesita, y la transferencia pasaría a tener dos pasos | Si una transferencia empieza a tardar días |
| Liberación automática de productos apartados | Un vendedor lo hace a mano hoy | Si las reservas olvidadas bloquean ventas |
| Precios, clientes y facturas | Nadie los pidió | Con un pedido nuevo |
| "Nunca falle" | Una hora en papel es aceptable, así que un servidor basta | Si cambia el costo de una hora |

2. El tercer almacén ya cabe: R1 trata los almacenes como registros con un código, así que uno nuevo es un registro nuevo. El correo queda fuera de 1.0: Marina dijo que una lista basta para decidir qué comprar, así que vuelve a mirarlo con los gráficos, después del primer mes. La foto también queda fuera: ninguna frase la pide y ningún requisito falla. Ninguno necesita una pregunta ahora, porque ninguna respuesta cambiaría la versión 1.0.

3. Un ejemplo: "En la versión 1.0, los productos apartados siguen apartados hasta que un vendedor los libere, como hacen hoy. El servicio mostrará cuántos están apartados. Si los olvidados empiezan a bloquear ventas, avísanos y estudiaremos una liberación automática. ¿Esto funciona para la temporada alta?"

Un buen mensaje dice primero qué queda fuera, usa las palabras del cliente, dice qué hace la tienda mientras tanto, da una señal para volver a mirarlo y deja espacio para un "no".

[Volver a la lección](../scope-and-non-goals/README.es.md)

## Riesgos e incertidumbres

1. Los resultados en Linux, con PostgreSQL 17 en Docker. Primero, `--sellers 1`:

```text
sales accepted:        1
sold without stock:    0
balance in the table:  4
```

Un vendedor solo acierta, y eso es lo que ves cuando pruebas a mano. Después, `--sellers 5`:

```text
sales accepted:        5
sold without stock:    0
balance in the table:  4
```

Este es el más peligroso. No se vendió nada sin existencias, así que nadie se queja, pero el estante está vacío y la tabla dice 4. Los próximos clientes comprarán unidades que no existen. Por último, `--pause 0`:

```text
sales accepted:        20
sold without stock:    15
balance in the table:  4
```

Un vendedor más rápido no cierra el intervalo. En ocho ejecuciones aquí, las 20 ventas pasaron todas las veces, y el saldo final fue 3 una vez. Tus números pueden ser distintos, porque cada ejecución tiene su propio ritmo. Incluso una ejecución con solo 5 ventas no demostraría que el código es seguro.

2. Una tabla posible. Las palabras de probabilidad y pérdida son un juicio, y las tuyas pueden ser otras:

| Riesgo | Probabilidad | Pérdida | Respuesta |
|---|---|---|---|
| Dos ventas simultáneas pasan por las mismas unidades | Alta: ya ocurrió | Alta | Un experimento en la primera semana, y la prueba de Q1 antes de que algo dependa de ello |
| El saldo y su historial no coinciden | Media | Alta | Ambos cambian en una transacción, y una consulta busca diferencias |
| El primer conteo se escribe mal | Alta | Media | Correcciones hechas por gerentes, con registro de quién las hizo |
| Marina ve el servicio solo al final | Media | Alta | Una demostración al final de cada hito |

Debajo de la tabla, una línea guarda el resultado del experimento: "Leer y después escribir vendió 20 unidades cuando había 5, en PostgreSQL 17. R3 necesita la prueba de Q1 y una decisión, antes de entregar la primera salida."

3. Un ejemplo: "Solo puedo trabajar los fines de semana, y dos ya están ocupados. Probabilidad alta, pérdida media. Respuesta: contar solo los libres en la estimación." Un buen riesgo dice qué pasaría, cuánto costaría y una acción con un momento. Si la acción es "esforzarme más", escribe otra.

[Volver a la lección](../risks-and-unknowns/README.es.md)

## Porciones verticales

1. Solo el tercero es una porción. "Crear todas las tablas" se convierte en "ver cuántas unidades de cada producto hay en cada almacén", con las tablas que esto necesita. "Escribir el código de las reservas" se convierte en "apartar unidades y ver bajar la cantidad disponible". "Escribir las pruebas" desaparece, porque cada porción trae las suyas.

2. Un plan posible. Es el que sigue esta guía:

| Orden | Porción | Requisitos | Hito |
|---:|---|---|---|
| 1 | El servicio inicia, llega a la base de datos y lo dice | Q4 | 0.1 |
| 2 | Las tablas existen, con datos de ejemplo y las preguntas del cliente respondidas | R1, R2, R7 | 0.2 |
| 3 | Registrar una entrada y una salida | R3, Q1 | 0.3 |
| 4 | Transferir entre almacenes | R4 | 0.3 |
| 5 | Apartar, liberar y entregar | R5, Q2 | 0.3 |
| 6 | Iniciar sesión, limitar correcciones y registrar quién las hizo | R6 | 0.4 |
| 7 | Demostrar las reglas, empaquetar y entregar | Q3 | 0.5 a 1.0 |

Dos líneas no son porciones perfectas, y es mejor decirlo. La porción 2 todavía no tiene ruta: Marina ve las respuestas de consultas sobre datos de ejemplo. Aun así es más que "todas las tablas", porque responde sus preguntas. La porción 7 trata de la entrega, así que su público es la persona que va a operar el servicio.

3. Dos ejemplos. Las porciones 2 y 3 no pueden cambiar de lugar, porque una salida necesita un saldo. Las porciones 4 y 5 sí: ninguna usa la otra, así que pregunta a Marina cuál le hace más falta a la tienda.

Un buen plan tiene algo que mostrar en cada línea, cubre todos los requisitos, trata el mayor riesgo lo antes posible y aun así deja algo útil si te detienes en cualquier línea a partir de la 3.

[Volver a la lección](../vertical-slices/README.es.md)

## Issues e hitos

1. Al menos estas: ¿qué productos, y para qué? ¿Qué pasa hoy cuando se ejecuta por segunda vez? ¿Qué debería pasar: nada, un error o todo desde cero? ¿Se conservan los datos que alguien cambió? También une dos resultados con "y", así que pueden ser dos issues.

2. Un ejemplo comentado, para los datos de ejemplo:

```markdown
# Load sample data that explains every balance

Milestone: 0.2. Requirements: R1, R2, R7.

## Why
Marina needs numbers that look like her shop to judge the answers of the service.

## Ready when
- [ ] One command loads lamps, cables and switches, and the warehouses North and South.
- [ ] Each balance is the sum of its history.
- [ ] One product has no units in a warehouse, because that case must be visible.
- [ ] A second run adds nothing and does not fail.

## Not here
The real count of the first day. All names and numbers are invented.
```

El título es un resultado: datos que explican cada saldo. Cada comprobación se puede ver ejecutando algo. La tercera trae un caso que la gente olvida, y la última parte evita que alguien le pida a Marina sus hojas de cálculo.

Las otras dos pueden tener estas comprobaciones:

- **Las tablas existen:** una base de datos vacía las recibe con un comando; un código de producto repetido se rechaza; un saldo por debajo de cero se rechaza; el servicio dice que no está listo mientras faltan las tablas. Fuera de aquí: cualquier ruta para cambiar datos.
- **Las preguntas se responden:** cuántas unidades de cada producto hay en cada almacén, también cuando no hay ninguna; por qué Norte tiene este número de lámparas, con una línea para cada cambio; qué se vendió en un mes. Cada resultado se comprobó a mano. Fuera de aquí: gráficos y rutas.

3. Palabras comunes que corregir son "correcto", "completo", "todos" y "como acordamos". Una buena issue tiene un título con un resultado, al menos un ID de requisito, de tres a cinco comprobaciones que otra persona puede repetir, un rechazo o un caso vacío entre ellas y un límite. Si ninguna de tus tres issues se puede terminar sola, son una sola.

[Volver a la lección](../issues-and-milestones/README.es.md)

## Estimar y replanificar

1. Los números son tuyos. Un ejemplo de línea: "Porción 4, transferir: 4 a 8. El mayor, si los dos lados no cambian juntos en el primer intento." Una buena tabla tiene un número menor y uno mayor en cada línea, un problema concreto junto al mayor, las pruebas dentro de las horas y columnas vacías para el tiempo real. Si todas las porciones tienen el mismo rango, todavía no las miraste una por una.

2. Hay 48 horas, y las cinco porciones necesitan de 40 a 70. Solo cabe si casi nada sale mal, así que no lo prometas:

| Entrega el primero de marzo | Menor | Mayor | ¿Cabe en 48? |
|---|---:|---:|---|
| Las cinco porciones | 40 | 70 | Solo con suerte |
| Sin la 5 | 32 | 56 | Quizá, no con seguridad |
| Sin la 4 y la 5 | 28 | 48 | Sí, sin margen |

Una buena propuesta: prometer la 3, la 6 y la 7, y hacer la 4 y la 5 después si hay tiempo. La porción 3 detiene la pérdida que dio origen al proyecto, la 6 controla las correcciones del primer conteo, y sin la 7 nadie usa nada. Hasta que exista la 4, la tienda registra una salida en Norte y una entrada en Sur, dos pasos que alguien puede olvidar. Hasta que exista la 5, los productos apartados quedan en papel, y un vendedor debe mirar el papel antes de vender. Ambas cosas tienen un costo, así que Marina debe aceptarlas. Otra elección entre la 4 y la 5 también puede ser correcta, si ella dice cuál duele más.

Esto es solo un ejercicio sobre recortes. En la guía construirás todas las porciones, en el orden del plan.

3. Un ejemplo: "No todo estará listo el primero de marzo. Ese día tendrás entradas, salidas que nunca superan las existencias y correcciones con el nombre de quien las hizo. Las transferencias y los productos apartados pueden llegar después: hasta entonces, una transferencia se registra como una salida y una entrada, y los productos apartados quedan en papel. Si solo una de las dos cosas puede estar lista a tiempo, ¿cuál prefieres? Dentro de tres semanas te cuento cómo vamos."

Un buen mensaje empieza por la mala noticia, dice qué es seguro, ofrece una elección que ella puede hacer, dice cuándo llega la próxima noticia y no culpa a nadie. Registra el cambio también en `docs/plan.md`, con la fecha y el motivo, y deja legible el plan anterior.

[Volver a la lección](../estimating-and-replanning/README.es.md)
