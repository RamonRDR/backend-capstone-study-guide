# Elegir entre alternativas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Comparar dos diseños por los requisitos que cumplen y por el coste de cambiar después

## Prerrequisitos

[Capas y dependencias](../layers-and-dependencies/README.es.md), y tu `docs/requirements.md`. Esta lección solo necesita papel.

## Conceptos

"¿Qué diseño es mejor?" no tiene respuesta. ¿Mejor para qué? Dos preguntas hacen útil la comparación:

1. **¿Qué requisitos cumple cada uno?** Usa la lista que escribiste en M01, con sus números. Una ventaja que no sirve a ningún requisito no cuenta.
2. **Si me equivoco, ¿cuánto cuesta cambiar después?** Algunas elecciones se deshacen en una tarde. Otras pierden algo que no vuelve nunca, casi siempre datos.

La segunda pregunta también dice cuánto tiempo pensar. Si el cambio es barato, elige la alternativa más sencilla y sigue. Guarda la comparación larga para lo que es caro de deshacer: los datos, el contrato con los clientes y la dirección de las capas.

## Ejemplos

El saldo es el corazón de Stockhouse, y hay dos formas obvias de guardarlo. En un caso inventado, el Norte compra 40 lámparas y vende 15:

```text
A. Only the number        B. Only the history
   LAMP  NORTH  25           LAMP  NORTH  +40  purchase
                             LAMP  NORTH  -15  sale
```

Ahora la comparación, un requisito en cada fila:

| Requisito | A. Solo el número | B. Solo el historial |
|---|---|---|
| R2, decir el saldo | Leer una fila | Sumar todas las líneas, y hay más cada mes |
| Q1, 20 ventas al mismo tiempo | Hay una fila que la base de datos puede bloquear | No hay una fila del saldo, solo las del historial |
| R7, explicar el saldo | No es posible | Es la explicación misma |
| Costo de cambiar después | El pasado se pierde: nadie puede crear las líneas que no se registraron | Bajo: sumar todo una vez y guardar el resultado |

## Resultados esperados

La alternativa A falla en R7, y su error no se puede reparar. La B cumple R7, pero dificulta Q1 y R2. Cuando cada alternativa falla en algo que necesitas, busca una tercera: guardar los dos. Una salida añade una línea al historial y cambia el número, las dos cosas juntas o ninguna.

La tercera alternativa también tiene un precio. El mismo hecho está ahora en dos lugares, y pueden no coincidir si algún código cambia solo uno. Así que la elección trae dos deberes: el historial es la verdad, y algo debe buscar diferencias. M03 construye esa comprobación.

## Errores comunes

Comparar la alternativa que te gusta con una mala: una comparación injusta no convence a nadie que la lea después. Dar puntos del 1 al 5 y sumarlos: un requisito que falló desaparece dentro del promedio. Elegir la alternativa que "escala" cuando ningún requisito lo pide.

## Seguridad

Incluye en la comparación lo que cada diseño guarda sobre las personas. Un historial también dice cuándo trabajó y vendió cada persona. Registra lo que pide un requisito, como quién corrigió un saldo en R6, y nada "por si acaso".

## Actividad guiada

Ahora otra elección. Un cliente le pide a Lumen que aparte 20 lámparas, y el Norte tiene 25. Dos diseños:

- **A.** Restarlas de inmediato. El saldo pasa a 5, con una línea de -20 en el historial. Si el cliente desiste, añadir una línea de +20.
- **B.** Dejar el saldo en 25 y registrar una reserva de 20. Lo que se puede vender es la diferencia, 5.

Arma la tabla para R2, R3, R5 y R7, y añade la fila del costo de cambiar después. Luego elige uno y escribe qué dificulta tu elección. Guarda la tabla: decisiones como esta reciben una página en la próxima lección. Compara con la [respuesta](../answers/README.es.md#elegir-entre-alternativas).

## Resumen

Compara por requisito y por el costo de equivocarte. Si las dos alternativas fallan en algo importante, busca una tercera y di cuánto cuesta.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Capas y dependencias](../layers-and-dependencies/README.es.md) · [Siguiente: Registros de decisiones](../decision-records/README.es.md)
