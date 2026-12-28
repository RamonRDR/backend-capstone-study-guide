# Escribir requisitos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escribir requisitos funcionales y de calidad que otra persona pueda comprobar

## Prerrequisitos

[Hacer las preguntas correctas](../asking-the-right-questions/README.es.md), con las respuestas de Marina en `docs/requirements.md`.

## Conceptos

Marina escribió "un sistema moderno que nunca falle". Si entregas el primero de marzo y ella dice "esto no es moderno", ¿quién tiene razón? Nadie puede decirlo. Un **requisito** es una frase que termina este tipo de discusión: alguien que no te conoce puede mirar el servicio y responder sí o no.

Hay dos tipos:

- **Funcional:** qué hace el servicio. "Mover unidades entre almacenes."
- **De calidad:** qué tan bien lo hace. Necesita un número o una situación, y una forma de comprobarlo.

Una prueba útil es preguntar: "¿qué mostraría para demostrar que esto no se cumple?" Para "no dejar nunca que un saldo baje de cero", mostrarías un saldo de -3. Para "moderno", no hay nada que mostrar.

Da a cada requisito un ID corto y escribe de dónde vino. El ID permite que una prueba, una issue o un commit apunte a él. El origen te protege: un requisito que no vino de ninguna frase ni de ninguna respuesta puede ser solo un deseo tuyo. Esto tiene un costo, porque la lista debe cambiar cuando Marina cambia de idea. Así que mantenla en una página.

## Ejemplos

La frase 3 del mensaje dice que dos vendedores miraron el mismo número y vendieron 12 lámparas que no existían. De ella salen dos requisitos:

| ID | Requisito | Origen o comprobación |
|---|---|---|
| R3 | Registrar entradas y salidas, y no dejar nunca que un saldo baje de cero | De la frase 3 |
| Q1 | Con 20 salidas simultáneas de 1 unidad y 5 unidades en existencia, exactamente 5 se aceptan | Comprobado por una prueba automatizada |

Compara con dos versiones más débiles de la misma idea. "El sistema debe ser confiable" no se puede comprobar. "El sistema debe bloquear la fila del saldo" se puede comprobar, pero es una solución, y cierra una elección que todavía no estudiaste.

## Resultados esperados

R3 y Q1 se parecen, y ambos son necesarios. Un vendedor solo puede demostrar R3 en un día normal, y el servicio todavía puede fallar en Q1 en un día agitado. Los números 20 y 5 son nuestros: bastante pequeños para una prueba y bastante grandes para provocar el problema. La palabra "exactamente" también importa: aceptar 3 perdería ventas.

## Errores comunes

Inventar un número para parecer serio: "responde en 200 ms" solo es útil si alguien espera la respuesta y tú vas a medirlo. Marina nunca se quejó de la velocidad, así que ese requisito todavía no existe. Unir tres requisitos con "y además": uno puede estar listo mientras los otros no. Escribir las pantallas y tablas de tu solución: un requisito dice qué, y el diseño dice cómo.

## Seguridad

Escribe también lo que debe estar limitado, no solo lo que debe ser posible. "Un saldo se puede corregir" es peligroso. "Solo gerentes corrigen un saldo, y el servicio registra quién lo hizo" protege la tienda, y vino de la misma frase.

## Actividad guiada

1. Di qué está mal en cada frase y reescríbela o quítala: (a) "El sistema nunca falla." (b) "La lista de saldos abre rápido." (c) "El servicio tiene un índice en el código del producto." (d) "El proyecto es fácil para quien llega al equipo."
2. En `docs/requirements.md`, escribe R3 y Q1. Después escribe los requisitos funcionales que vienen de las frases 1, 2, 4, 5 y 6, cada uno con su origen.
3. Escribe un requisito de calidad, con su comprobación, para cada situación: la conexión de un vendedor se corta, y la misma petición se envía otra vez; la base de datos se detiene un minuto y vuelve.

Solo después compara con la [respuesta](../answers/README.es.md#escribir-requisitos), y usa sus números, porque las próximas lecciones los mencionan.

## Resumen

Un requisito lo puede comprobar otra persona, dice de dónde vino y deja abierta la solución. Cuando una palabra como "moderno" no tiene comprobación, encuentra la preocupación que hay detrás o déjala fuera.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Hacer las preguntas correctas](../asking-the-right-questions/README.es.md) · [Siguiente: Criterios de aceptación](../acceptance-criteria/README.es.md)
