# Recursos y operaciones

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Convertir las historias en recursos, métodos y códigos de estado antes de escribir rutas

## Prerrequisitos

[Registros de decisiones](../decision-records/README.es.md), con `docs/domain.md` y `docs/acceptance.md` abiertos.

## Conceptos

Una ruta es fácil de escribir y difícil de retirar, porque otros programas empiezan a llamarla. Así que decide la lista de operaciones en papel, donde un cambio cuesta una línea. Recorre cada historia y haz tres preguntas:

1. **¿Cuál es el recurso?** Normalmente un nombre de `docs/domain.md`, en plural: `/products`, `/movements`.
2. **¿Qué hace el cliente con él?** `GET` lee y no cambia nada. `POST` pide al servidor que cree algo o inicie una acción. `PUT` reemplaza lo que existe en esa dirección por lo que envía el cliente.
3. **¿Cómo puede terminar?** Un éxito, y cada rechazo con su estado.

Stockhouse necesita pocos estados:

| Estado | Significado aquí |
|---:|---|
| 200 | Hecho, y aquí está el resultado |
| 201 | Se registró algo nuevo |
| 404 | Ese producto, almacén o reserva no existe |
| 409 | La petición es válida, pero no encaja con el estado del inventario ahora. Más tarde puede encajar |
| 422 | La petición misma está mal, y mañana seguirá mal |

Para las reglas generales sobre direcciones, hay una lección opcional, [recursos y diseño de URIs](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m04/resources-and-uris/README.es.md).

## Ejemplos

Toma la historia de la salida (R3): "quiero retirar lo que vendí, para que el siguiente vendedor vea el número real". Dos diseños parecen posibles:

```text
A. PUT /balances/LAMP-E27/NORTH    "the balance is now 15"
B. POST /movements                 "10 units of LAMP-E27 left NORTH, for a sale"
```

El Norte tiene 25 lámparas. Ana vende 10 y Bruno vende 5, al mismo tiempo. Sigue cada diseño:

| Paso | A. `PUT` del saldo | B. `POST` de un movimiento |
|---|---|---|
| Los dos leen | 25 y 25 | No necesitan leer |
| Ana envía | "Ahora son 15" | "Salieron 10" |
| Bruno envía | "Ahora son 20" | "Salieron 5" |
| El saldo dice | 20 | 10 |

## Resultados esperados

Con A, la venta de Ana desaparece, y el estante tiene 10 lámparas mientras el sistema dice 20. El cliente hizo la resta con un número viejo. Con B, el cliente dice qué ocurrió, y el servidor, que tiene el número actual, hace la cuenta. También recibe el motivo, que R7 necesita.

Así que la primera línea del contrato está lista. No existe una dirección para escribir un saldo, y es a propósito:

| Operación | Éxito | Rechazos |
|---|---|---|
| `POST /movements` | 201 | 404 código desconocido, 409 unidades insuficientes, 422 cantidad de 0 o -5 |

`POST` tiene su propio costo: si el cliente repite la petición porque la respuesta se perdió, la salida ocurre dos veces. Q2 ya pide una solución, y M04 la construye.

## Errores comunes

Copiar las tablas en las direcciones: Marina nunca pidió editar una fila. Poner la acción en la dirección de todo, como `/createMovement`: el método ya lo dice. Responder 200 con "error" en el cuerpo: un programa que lee el estado cree que la venta ocurrió.

## Seguridad

Marca ahora qué operaciones cambian algo. En M05 cada una necesitará una persona y un rol, y una ruta que nadie listó es una ruta que nadie protege.

## Actividad guiada

Crea `docs/api.md` con la tabla de operaciones. Empieza por la línea de arriba y añade lo que piden estas historias:

1. Listar los productos y decir cuántas unidades de un producto hay en cada almacén (R2).
2. Mover 10 lámparas del Norte al Sur (R4). ¿Es una operación o dos movimientos enviados por el cliente?
3. Apartar unidades y después liberarlas o entregarlas (R5).
4. Corregir un saldo equivocado (R6) y explicar un saldo con su historial (R7).

Para cada operación, escribe el éxito y los rechazos. Los campos del cuerpo vienen después, con cada ruta. Compara con la [respuesta](../answers/README.es.md#recursos-y-operaciones).

## Resumen

Empieza por la historia, no por la tabla. El cliente dice qué ocurrió, el servidor calcula, y el estado dice cómo terminó.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Registros de decisiones](../decision-records/README.es.md) · [Siguiente: Un solo formato de error](../one-error-format/README.es.md)
