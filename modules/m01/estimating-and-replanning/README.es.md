# Estimar y replanificar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Estimar en rangos, comparar con el tiempo real y cambiar el plan sin ocultarlo

## Prerrequisitos

[Issues e hitos](../issues-and-milestones/README.es.md), con los riesgos y las porciones en `docs/plan.md`.

## Conceptos

Marina pregunta: "¿estará listo el primero de marzo?" No lo sabes, y ella igual necesita una respuesta. "Diez horas" suena seguro y casi siempre es falso. Un **rango** es más honesto: "de 6 a 12 horas" dice cuánto sabes y cuánto no.

- El número menor es el tiempo si nada sale mal.
- El número mayor es el tiempo si ocurre uno de los problemas que ya puedes imaginar. No es el peor caso de todos.
- Cuando el número mayor es mucho más grande que el menor, por ejemplo cuatro veces, todavía no entiendes el trabajo. Divídelo o haz un experimento.

Cuenta horas de trabajo, no días, y cuenta pruebas, lectura y correcciones, no solo escribir código. Cuando una porción termine, escribe el tiempo real **al lado** de la primera estimación. Nunca borres el número anterior, porque la diferencia es lo que te enseña a estimar la siguiente.

Cuando el trabajo ya no cabe, algo debe moverse. La fecha es de Marina: la temporada alta no espera. La calidad protege a la tienda de las 12 lámparas. Queda el alcance, y ella decide contigo qué sale. Recortar en silencio, o saltarse pruebas sin decirlo, solo lleva el problema al 2 de marzo.

## Ejemplos

Este es un plan después de dos porciones, en horas. Los números son un ejemplo, no una medición:

| Porción | Primera estimación | Real | Qué aprendimos |
|---:|---|---:|---|
| 1 | 3 a 6 | 5 | Preparar PostgreSQL llevó más tiempo que el código |
| 2 | 6 a 12 | 14 | El índice y la comprobación del historial no estaban en la estimación |
| 3 | 6 a 10 | | Cambió a 8 a 14 después de la porción 2 |

## Resultados esperados

La porción 1 quedó dentro de su rango. La porción 2 pasó el límite alto por 2 horas, y el motivo está escrito: había trabajo fuera de la lista. Eso es más útil que "tardo demasiado". El nuevo rango de la porción 3 viene de ese motivo, no del miedo, y su primera estimación sigue visible.

Dos porciones son poca evidencia. Bastan para dudar de los demás rangos, y no bastan para calcular una corrección exacta.

## Errores comunes

Dar el número menor al cliente: la gente recuerda el número y olvida el "si". Sumar horas en silencio "por seguridad": escribe el rango y su motivo. Contar 40 horas por semana cuando tienes 8: mira antes tu agenda. Esperar a la última semana para decir que hay retraso: en el ejemplo, el plan ya avisaba después de la porción 2.

## Seguridad

Con la presión del plazo es cuando desaparecen las protecciones. Decide hoy, sin prisa, qué no se recorta nunca. Aquí son la prueba de Q1, el límite para corregir y el registro de quién corrigió.

## Actividad guiada

1. En `docs/plan.md`, escribe un rango para cada porción de tu plan que sigue abierta. Junto a cada número mayor, nombra el problema que imaginaste. Deja las columnas para el tiempo real y para lo que aprendiste, y complétalas cuando termine cada porción.
2. Ahora una situación inventada. Faltan seis semanas para el primero de marzo, con 8 horas en cada una. Las porciones abiertas son: 3 (registrar entradas y salidas), 8 a 14; 4 (transferir), 4 a 8; 5 (apartar), 8 a 14; 6 (inicio de sesión y correcciones), 8 a 14; 7 (entregar), 12 a 20. ¿Cabe? ¿Qué porciones salen de la entrega del primero de marzo, y qué hace la tienda mientras tanto?
3. Escribe el mensaje para Marina sobre esto, en un máximo de cinco frases.

Compara con la [respuesta](../answers/README.es.md#estimar-y-replanificar). Después haz el commit de la carpeta `docs`: tu plan es parte del proyecto.

## Resumen

Estima en rangos, guarda el primer número junto al real y usa la diferencia. Cuando el trabajo no quepa, recorta el alcance con el cliente, pronto y por escrito. Tu plan está listo, y el próximo módulo lo convierte en un diseño.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Issues e hitos](../issues-and-milestones/README.es.md)
