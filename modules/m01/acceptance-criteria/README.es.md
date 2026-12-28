# Criterios de aceptación

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Describir el resultado esperado de una historia con ejemplos, incluido un rechazo

## Prerrequisitos

[Escribir requisitos](../requirements/README.es.md), con R1 a R7 y Q1 a Q4 en `docs/requirements.md`.

## Conceptos

"No dejar nunca que un saldo baje de cero" parece claro. Pero Norte tiene 25 lámparas y alguien pide 26. ¿El servicio rechaza todo o entrega 25? ¿Qué lee el vendedor? ¿Queda registrado el intento? Dos personas programarían dos cosas distintas, y ambas dirían que R3 está listo.

Los **criterios de aceptación** son ejemplos que cierran esas dudas antes del código. Cada uno tiene tres partes: lo que existe antes, una acción y el resultado esperado. Los números concretos son mejores que las palabras, porque "una salida normal" significa algo distinto para cada lector.

Los ejemplos pertenecen a una **historia**, una frase que dice quién lo necesita y por qué. Para elegirlos, mira cuatro lugares:

1. El caso común.
2. El último valor aceptado y el primero rechazado.
3. Un pedido que nunca tiene sentido, como una cantidad negativa.
4. La situación que causó el problema del cliente.

Los ejemplos no lo cubren todo, y cuarenta esconderían los importantes. De cinco a ocho por historia suelen bastar.

## Ejemplos

La historia de R3, escrita con Marina: "Como vendedor, quiero registrar la salida de lo que vendí, para que el siguiente vendedor vea el número real." Los tres primeros ejemplos:

| Antes | Acción | Esperado |
|---|---|---|
| Norte tiene 25 lámparas | Retirar 10 | Aceptado. Norte tiene 15, y el historial tiene una línea más, con -10 |
| Norte tiene 25 lámparas | Retirar 25 | Aceptado. Norte tiene 0 |
| Norte tiene 25 lámparas | Retirar 26 | Rechazado, y la respuesta dice que 25 están disponibles. Norte sigue con 25, y el historial no cambia |

## Resultados esperados

Las tres líneas responden las preguntas del principio. Nada se entrega en parte, el vendedor lee cuántas unidades quedan, como pidió Marina, y un intento rechazado no entra en el historial. Esta última parte es la que la gente olvida: un rechazo tiene dos resultados, lo que ve el vendedor y **lo que no cambió**.

Los ejemplos no mencionan una dirección, un código de estado ni una tabla. Marina puede leerlos y decir "sí" o "no, así no". En un hito posterior, cada línea se convierte en una prueba automatizada.

## Errores comunes

Solo el camino feliz: sacar 10 de 25 funciona también en el servicio equivocado. "Aparece un error" como resultado esperado: una caída también es un error, así que di qué lee la persona. Dos acciones en un ejemplo: cuando falla, no sabes cuál falló. Saltarse el límite exacto: muchos defectos viven entre 25 y 26.

## Seguridad

Usa clientes y cantidades inventados en los ejemplos. Se copiarán en pruebas, issues y demostraciones, y un nombre real en uno de ellos termina en muchos lugares.

## Actividad guiada

1. Crea `docs/acceptance.md` con la historia y los tres ejemplos. Después añade tres líneas: las unidades apartadas, una cantidad que nunca tiene sentido y el día de las 12 lámparas. En la primera, Norte tiene 25 lámparas, 20 de ellas están apartadas, y un vendedor quiere 10.
2. Escribe la historia y cuatro ejemplos de R4, mover unidades entre almacenes. Dos de ellos deben ser rechazos.
3. Un servicio acepta la salida de 26 y deja Norte con 0. ¿Qué línea lo detecta? ¿Qué error seguiría pasando si esa línea terminara en la palabra "Rechazado"?

Compara con la [respuesta](../answers/README.es.md#criterios-de-aceptación).

## Resumen

Un criterio de aceptación es un ejemplo con un estado anterior, una acción y un resultado esperado. Incluye el límite exacto y un rechazo, y di qué deja intacto el rechazo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Escribir requisitos](../requirements/README.es.md) · [Siguiente: Alcance y lo que queda fuera](../scope-and-non-goals/README.es.md)
