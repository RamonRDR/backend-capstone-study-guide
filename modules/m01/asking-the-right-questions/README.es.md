# Hacer las preguntas correctas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Convertir las dudas de un pedido en preguntas cuyas respuestas cambian la solución

## Prerrequisitos

[Tu ritmo de trabajo](../../m00/working-rhythm/README.es.md), y el archivo `request.md` con el mensaje de Marina separado en hechos, deseos y dudas.

## Conceptos

Tienes una lista de dudas, y Marina tiene poco tiempo. Enviarle todo es tan malo como no preguntar nada: después de la décima pregunta, las respuestas se vuelven cortas y descuidadas. Así que elige.

Para cada duda, imagina dos respuestas distintas. Si llevan a dos servicios distintos, pregunta. Si llevan al mismo, no preguntes: decide y anota lo que decidiste.

Después escribe la pregunta de modo que una persona que lleva una tienda pueda responderla:

- **Pregunta por el trabajo, no por la solución.** Ella sabe qué pasa en la tienda. Tú sabes qué puede hacer una base de datos.
- **Pregunta una cosa a la vez.** Dos preguntas en una frase suelen recibir una sola respuesta.
- **No sugieras la respuesta.** "No necesitas X, ¿verdad?" recibe un "verdad", y no aprendes nada.

## Ejemplos

Tres dudas pasan por la prueba de las dos respuestas:

| Duda | Si la respuesta es A | Si la respuesta es B | ¿Preguntar? |
|---|---|---|---|
| ¿Y las cajas entre dos almacenes? | Quiere verlas: una transferencia tiene dos pasos y un estado nuevo | No quiere: una transferencia es un paso | Sí |
| ¿Las hojas de cálculo desaparecen? | Desaparecen: alguien escribe el primer conteo, una vez | Siguen: hay que mantener ambos iguales cada día | Sí |
| ¿El código de un producto puede tener minúsculas? | Sí: una regla sobre los códigos | No: otra regla sobre los códigos | No, decídelo |

Ahora el texto. La primera duda podría ser "¿una transferencia debe ser atómica?", y Marina no la entendería. Mejor pregunta: "Cuando las cajas salen de Norte, ¿qué necesitas ver hasta que lleguen a Sur?"

## Resultados esperados

Marina responde las dos preguntas en un minuto:

- Cajas: "No necesito verlas en camino. Basta con que salgan de un lado y entren en el otro."
- Hojas de cálculo: "Sí, desaparecen. El primer día contamos todo y escribimos el resultado."

Cada respuesta quitó trabajo: un estado que no vas a construir y una sincronización que nadie va a mantener. La segunda también trajo algo nuevo: el primer conteo lo escribirá una persona, que puede equivocarse. Una buena respuesta a menudo abre otro tema, así que deja espacio para ello.

## Errores comunes

Responder por el cliente: "seguro que quiere ver las cajas" cuesta una semana cuando es falso. Preguntar por una solución: "¿quieres una aplicación móvil?" siempre suena bien, así que pregunta qué quiere decidir con ella. Guardar las respuestas solo en tu memoria o en un chat: en un mes, nadie sabrá por qué la transferencia tiene un solo paso.

## Seguridad

Con un cliente real, pide permiso antes de publicar las respuestas. Cómo pierde productos una tienda y quién puede corregir los números es información del negocio, incluso sin nombres. Aquí todo es inventado.

## Actividad guiada

Los documentos de tu plan van en `my-stockhouse/docs`. En `my-stockhouse`, crea la carpeta con `mkdir docs`. Escribe en tu idioma y deja los nombres del código en inglés.

1. Para cada duda de `request.md`, escribe dos respuestas posibles y qué cambia cada una. Quita las preguntas que no cambian nada.
2. Una persona del equipo preparó estas cuatro preguntas. Reescribe cada una: "¿Necesitas alta disponibilidad?", "¿Las reservas deben tener un TTL?", "No necesitas gráficos, ¿verdad?" y "¿Qué roles y permisos quieres?"
3. Crea `docs/requirements.md` con una tabla de dos columnas, pregunta y respuesta, solo con tus preguntas escritas. Después abre la [respuesta](../answers/README.es.md#hacer-las-preguntas-correctas), donde Marina responde, y completa la tabla con sus palabras.

## Resumen

Pregunta solo cuando dos respuestas llevan a dos servicios distintos. Pregunta por el trabajo, con las palabras del cliente, y anota la respuesta donde todo el equipo pueda encontrarla.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Escribir requisitos](../requirements/README.es.md)
