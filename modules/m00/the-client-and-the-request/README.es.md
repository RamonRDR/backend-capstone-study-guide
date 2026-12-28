# El cliente y el pedido

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Leer el pedido de una empresa ficticia y separar hechos, deseos y dudas

## Prerrequisitos

[Comprobar si estás listo](../readiness-check/README.es.md).

## Conceptos

Los clientes rara vez envían una lista de requisitos. Cuentan una historia, con problemas, ideas y prisa en el mismo mensaje. Si empiezas a programar a partir de la historia, construirás tu interpretación. Así que primero separa lo que recibiste en tres grupos:

- **Hecho:** algo que pasa o pasó, y que alguien podría mostrarte.
- **Deseo:** lo que el cliente quiere que sea distinto. Puede ser esencial o solo un extra.
- **Duda:** lo que todavía no puedes construir, porque el mensaje permite dos lecturas distintas.

Una frase puede ir a más de un grupo. No resuelvas las dudas ahora ni las escondas. Una duda anotada cuesta una pregunta. Una duda que respondiste por tu cuenta, en silencio, cuesta rehacer el trabajo.

## Ejemplos

El cliente de esta guía es Lumen Supplies, una empresa ficticia que vende productos eléctricos. La gerente, Marina, envió este mensaje:

1. "Vendemos lámparas, cables e interruptores, y los guardamos en dos almacenes, Norte y Sur."
2. "Hoy cada almacén tiene su propia hoja de cálculo."
3. "El mes pasado vendimos 12 lámparas que no teníamos. Dos vendedores miraron el mismo número al mismo tiempo."
4. "A veces unas cajas van de un almacén al otro, y durante unas horas nadie sabe dónde están."
5. "Cuando un cliente necesita tiempo para decidir, apartamos los productos."
6. "Solo algunas personas deberían poder corregir los números, y quiero saber quién lo hizo."
7. "Sería bonito tener una aplicación con gráficos."
8. "Necesito un sistema moderno que nunca falle, lo antes posible."

## Resultados esperados

Estas son las tres primeras frases, separadas:

| Frase | Hecho | Deseo | Duda |
|---|---|---|---|
| 1 | Tres tipos de producto, dos almacenes | Ninguno | ¿Puede abrir un tercer almacén? |
| 2 | Dos hojas de cálculo separadas | Un solo lugar para ambos, pero no lo dijo | ¿Las hojas desaparecen o siguen junto al sistema? |
| 3 | 12 lámparas vendidas sin existencias, con la causa | No vender nunca lo que no existe | ¿Qué debe ver el segundo vendedor? |

La frase 3 es la más valiosa: tiene un número, una causa y una pérdida. La palabra "moderno", de la frase 8, no tiene nada de eso.

## Errores comunes

Convertir un deseo en un hecho: "necesitan una aplicación" es tu conclusión, no lo que pasa hoy. Descartar una frase vaga: "que nunca falle" esconde una preocupación real, y una pregunta puede encontrarla. Escribir dudas técnicas para el cliente: Marina puede decir cuánto tiempo quedan apartados los productos, pero no qué índice crear.

## Seguridad

Los pedidos reales traen nombres, precios y quejas reales. Mantenlos fuera de un repositorio público. Aquí la empresa, Marina y los números son inventados, así que puedes publicar tus notas.

## Actividad guiada

Copia el mensaje en un archivo llamado `request.md`. Debajo, haz la misma tabla para las frases 4 a 8. Escribe cada duda como una pregunta que Marina pueda responder sin saber programar. Marca las dos dudas que más cambiarían el proyecto.

Compara con la [respuesta](../answers/README.es.md#el-cliente-y-el-pedido). Tus dudas pueden ser distintas y también buenas.

## Resumen

Antes de planificar, separa el mensaje en hechos, deseos y dudas. Conserva las palabras del cliente y escribe cada duda como una pregunta. El próximo módulo las convierte en requisitos.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Comprobar si estás listo](../readiness-check/README.es.md) · [Siguiente: El proyecto Stockhouse](../the-stockhouse-project/README.es.md)
