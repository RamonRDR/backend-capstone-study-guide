# Alcance y lo que queda fuera

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Decidir qué deja fuera la primera versión y registrar el motivo

## Prerrequisitos

[Criterios de aceptación](../acceptance-criteria/README.es.md).

## Conceptos

La lista de requisitos dice qué hace la versión 1.0. No dice qué pasó con la aplicación con gráficos, y Marina preguntará el primero de marzo. Si nadie lo escribió, ella recordará que lo pidió, y tú recordarás que era un "sería bonito". Los dos recuerdos son correctos.

El **alcance** es lo que entra en una versión. Un **elemento fuera del alcance** es algo razonable que decidiste dejar fuera. Escribe tres cosas sobre él:

- **Qué** queda fuera, con las palabras del cliente.
- **Por qué**, con un hecho o una respuesta, no con "falta de tiempo".
- **Cuándo volver a mirarlo**, con una señal que alguien pueda notar. "Más adelante" no es una señal.

Para decidir, haz dos preguntas. ¿Qué requisito falla sin esto? ¿Qué hace la tienda el primero de marzo si no está? Si ningún requisito falla y la tienda tiene una forma aceptable, puede esperar. El costo es real: alguien hará a mano lo que el servicio no hace, y decir que no exige una conversación.

## Ejemplos

La frase 7 dice "sería bonito tener una aplicación con gráficos". La respuesta de Marina fue que quiere decidir qué comprar, y que una lista bastaría. Ningún requisito falla, porque R2 ya da las cantidades. Así que la línea es:

| Qué | Por qué | Cuándo volver a mirarlo |
|---|---|---|
| Aplicación y gráficos | La decisión que hay detrás es qué comprar, y una lista la responde | Después del primer mes de uso |

Y así se lo cuentas: "La versión 1.0 no tiene aplicación ni gráficos. Tendrás una lista con la cantidad de cada producto en cada almacén, para decidir qué comprar. Después de un mes de uso, revisamos la lista contigo y vemos qué falta."

## Resultados esperados

Marina puede aceptar, o puede decir que la lista no basta. Ambos son buenos resultados en la primera semana, y solo el primero es bueno en la última. Observa que el mensaje empieza por lo que queda fuera, sin esconderlo al final, y que ofrece lo que el cliente necesita, no una disculpa.

## Errores comunes

Enumerar cosas absurdas, como "sin inteligencia artificial": un elemento fuera del alcance es algo que alguien podría esperar. Construir una parte "para facilitarlo después": media aplicación es trabajo hoy y una apuesta sobre mañana. Dejar fuera algo que un requisito necesita: sin el historial, R7 falla, así que no es una elección de alcance.

## Seguridad

La protección no es un extra que se recorta en silencio. Si una versión sale sin inicio de sesión, el plan debe decir quién puede llegar al servicio, y el cliente debe saberlo. En este proyecto, el inicio de sesión entra antes de 1.0 porque R6 lo necesita.

## Actividad guiada

1. En `docs/requirements.md`, crea la sección "Fuera de la versión 1.0" con la línea de los gráficos. Añade una línea para cada uno de estos, con motivos sacados del mensaje y de las respuestas de Marina: cajas "en camino"; liberación automática de productos apartados; precios, clientes y facturas; "nunca falle".
2. Una persona del equipo propone tres añadidos: un tercer almacén, un correo cuando un producto se está acabando y una foto de cada producto. Para cada uno, decide: ya cabe, queda fuera o necesita una pregunta a Marina.
3. Escribe a Marina, en un máximo de cuatro frases, que los productos apartados no se liberarán automáticamente.

Compara con la [respuesta](../answers/README.es.md#alcance-y-lo-que-queda-fuera).

## Resumen

Lo que queda fuera es una decisión como cualquier otra: qué, por qué y qué señal te hace volver a mirarlo. Cuéntaselo al cliente pronto, cuando la respuesta todavía puede cambiar el plan.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Criterios de aceptación](../acceptance-criteria/README.es.md) · [Siguiente: Riesgos e incertidumbres](../risks-and-unknowns/README.es.md)
