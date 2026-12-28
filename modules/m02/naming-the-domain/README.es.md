# Nombrar el dominio

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Elegir un nombre para cada idea del negocio y usarlo en el código, la base de datos y la API

## Prerrequisitos

[Estimar y replanificar](../../m01/estimating-and-replanning/README.es.md), con tus documentos en `my-stockhouse/docs/`.

## Conceptos

Antes de dibujar tablas o direcciones, mira las palabras. La misma palabra va al código, a la base de datos, a la API y a la conversación con Marina. Si cada lugar usa una distinta, todos traducen todo el tiempo, y una traducción equivocada se vuelve un defecto.

Dos problemas aparecen en casi todos los proyectos:

- **Dos palabras para una idea.** La tabla dice `products` y la API dice `items`. Quien llega pregunta cuál es la diferencia, y no hay ninguna.
- **Una palabra para dos ideas.** Este es peor, porque nadie pregunta. Dos personas están de acuerdo con una frase y se van con números distintos.

El remedio es una página, `docs/domain.md`, con tres columnas: el nombre, qué significa en una frase, y los nombres que no vas a usar. La tercera columna es la que más discusiones evita. La página cuesta un poco de cuidado: cuando un nombre cambia, cambia en todas partes en el mismo commit.

## Ejemplos

Marina llama al almacén y pregunta: "¿cuánto stock tenemos de la lámpara?" En el estante del Norte hay 25 lámparas, y 20 de ellas están apartadas para un cliente.

| Quién responde | Qué entendió | Número |
|---|---|---:|
| La persona que cuenta el estante | Todo lo que está en el almacén | 25 |
| La persona que vende | Lo que todavía se puede vender | 5 |

## Resultados esperados

Las dos respuestas son correctas, y una de ellas causa una venta equivocada. Por eso "stock" se queda solo en la conversación, y el proyecto recibe dos nombres:

| Nombre | Significado | No usar |
|---|---|---|
| `balance` | Cuántas unidades de un producto hay en un almacén ahora (saldo) | `stock`, `amount` |
| `available` | El saldo menos lo que está apartado (disponible) | `free` |

El código de esta guía está en inglés. Si tu cliente habla otro idioma, deja su palabra junto al nombre, para que nadie tenga que adivinar la pareja.

## Errores comunes

Elegir nombres a partir de la tecnología: "registro" y "datos" no dicen nada sobre lámparas. Escribir una página con 40 palabras: nombra solo lo que usan los requisitos. Usar "transacción" para una entrada de lámparas: en este proyecto la palabra es de la base de datos, y mezclar las dos cosas hace que el M04 sea muy difícil de leer.

## Seguridad

Los nombres aparecen en direcciones, errores y logs. No formes un código con datos personales, como una reserva con el nombre del cliente. Usa un código o un número que no signifique nada fuera del sistema.

## Actividad guiada

1. Lee tu `docs/requirements.md` y escribe `docs/domain.md`, con las tres columnas. Además de `balance` y `available`, necesitas nombres para: la cosa que se vende, el lugar, un cambio de un saldo, por qué ocurrió el cambio y las unidades apartadas.
2. Una persona del equipo envió los nombres de abajo. Para cada línea, di cuál de los dos problemas tiene, o que está bien, y escribe la corrección.

```text
a. table: warehouses        address: /depots
b. column: balances.stock   error field: "stock": 5
c. table: movements         address: /movements
d. "The sku of a lamp changes when the supplier changes."
```

Compara con la [respuesta](../answers/README.es.md#nombrar-el-dominio).

## Resumen

Un nombre para cada idea, y una idea para cada nombre. Escribe la página antes de las tablas y las direcciones, e incluye los nombres que rechazas.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Capas y dependencias](../layers-and-dependencies/README.es.md)
