# Revisar el diseño

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Recorrer cada historia en papel y encontrar lo que el diseño no responde

## Prerrequisitos

[Contrato y compatibilidad](../contract-and-compatibility/README.es.md), con todos tus documentos: requisitos, ejemplos de aceptación, nombres, decisiones y contrato.

## Conceptos

Cada documento puede parecer correcto solo, y el conjunto todavía puede tener un hueco. La reserva está en los nombres, la salida está en el contrato, y nadie escribió qué le hace una a la otra. Leer todo otra vez rara vez lo encuentra, porque cada página tiene sentido.

Un recorrido en papel sí. Tomas un ejemplo con números reales y haces el papel de la computadora. En cada paso solo puedes usar lo que está escrito:

1. Escribe el estado de antes: saldos, reservas e historial.
2. Envía la operación del contrato y sigue cada paso.
3. Escribe el estado de después y la respuesta, y compara con lo esperado.
4. Cuando tengas que decir "obviamente", detente. Encontraste algo que no está escrito.

Un hueco encontrado aquí cuesta una frase. Después de M03 puede costar una migración. Un recorrido tiene límites: encuentra lo que falta para las historias que tienes, y no la historia que nadie te contó.

## Ejemplos

Recorre una transferencia (R4). El Norte tiene 25 lámparas, el Sur tiene 3, y alguien mueve 10 del Norte al Sur:

| Pregunta | Qué dicen los documentos |
|---|---|
| ¿Qué operación? | `POST /transfers`, con 201 |
| ¿Qué saldos cambian? | El Norte pasa a 15 y el Sur a 13, los dos juntos o ninguno |
| ¿Qué entra en el historial? | Dos movimientos, -10 en el Norte y +10 en el Sur |
| ¿Con qué motivo? | `purchase`, `sale` o `correction`, y ninguno es verdad |
| ¿Y si el cliente repite la petición? | Q2 dice que el inventario cambia una vez, y el contrato no dice cómo marca el cliente una repetición |

## Resultados esperados

Los números funcionan, y el recorrido encuentra dos huecos reales en el diseño de esta guía. Ninguno impide M03, que crea productos, saldos y movimientos simples. Así que no se resuelven con prisa. Van a una lista al final de `docs/api.md`, cada uno con el momento en que debe tener respuesta:

```markdown
## Open questions

- Which reason do the two movements of a transfer have? Before the transfer slice, in 0.3.
- How does a client say "this is the same request again"? Before the first `POST` is used, in 0.3.
```

Una revisión que termina con preguntas abiertas es una buena revisión. El peligro es una pregunta que solo tú recuerdas.

## Errores comunes

Recorrer solo el caso feliz: los huecos viven en los rechazos. Corregir el diseño en tu cabeza mientras recorres: escribe la frase que falta, porque quien lea después no tiene tu cabeza. Seguir hasta que no quede ninguna pregunta: detente cuando la próxima porción pueda empezar.

## Seguridad

Haz un recorrido como alguien que quiere hacer trampa o que se equivoca: retirar -5, liberar la reserva de otra persona, enviar la misma entrega dos veces. Escribe qué responde el diseño hoy. Quién puede hacer cada cosa se decide en M05, pero la pregunta ya puede entrar en la lista.

## Actividad guiada

Una persona del equipo escribió los pasos de una salida. El texto tiene un hueco plantado:

```text
POST /movements, for a sale

1. If the quantity is less than 1: 422, invalid-request.
2. Find the product and the warehouse. If one is missing: 404, not-found.
3. Lock the row of the balance and read it.
4. If the quantity is greater than the balance: 409, not-enough-units,
   with the balance in the field "available".
5. Subtract the quantity and add one movement, in the same transaction.
6. Answer 201.
```

1. Recorre los seis ejemplos de la salida, que están en tu `docs/acceptance.md`: retirar 10, 25 y 26 de 25 lámparas; retirar 10 de 25 con 20 apartadas; retirar 0 o -5; y 20 vendedores retirando 1 de 5. Escribe el estado de después y la respuesta de cada uno.
2. ¿Qué ejemplo da un resultado equivocado? Corrige los pasos y di cuál de tus documentos ya tenía la respuesta.
3. El Norte tiene 25 lámparas y nada apartado. Al mismo tiempo, alguien vende 10 y otra persona aparta 20. ¿Qué debe hacer la operación `POST /reservations` para que tu corrección funcione?

Haz el commit de tus documentos: son el plan de M03 y M04. Compara con la [respuesta](../answers/README.es.md#revisar-el-diseño).

## Resumen

Haz el papel de la computadora con números reales y usa solo lo que está escrito. Corrige los huecos que impiden la próxima porción y pon un plazo a los demás.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Contrato y compatibilidad](../contract-and-compatibility/README.es.md)
