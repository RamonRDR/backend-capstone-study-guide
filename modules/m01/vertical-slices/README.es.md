# Porciones verticales

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Dividir el trabajo en porciones que van de la petición a la base de datos y se pueden mostrar

## Prerrequisitos

[Riesgos e incertidumbres](../risks-and-unknowns/README.es.md), con los riesgos en `docs/plan.md`.

## Conceptos

La forma natural de dividir un servicio es por capas: primero todas las tablas, después todas las reglas, después todas las rutas. Parece ordenado. Pero hasta que la última capa está lista, nada funciona, nadie puede probarlo, y todos los malentendidos esperan a la última semana.

Una **porción vertical** corta en la otra dirección. Toma una cosa pequeña que alguien quiere y la hace completa: la petición, la regla, la tabla y la prueba. Una porción es buena cuando puedes terminar esta frase: "cuando esté lista, Marina puede ver que..."

Dos reglas dan el orden. Una porción que otras necesitan va primero. Entre las demás, va primero la de mayor riesgo, porque todavía puede cambiar el plan.

Las porciones tienen un costo. Abres los mismos archivos muchas veces, y una tabla hecha para la primera porción puede tener que cambiar en la tercera. Por eso M03 enseña a cambiar una tabla con seguridad. A cambio, si el tiempo se acaba antes, tienes un servicio pequeño que funciona, y no tres capas que no se encuentran.

## Ejemplos

El mismo trabajo, dividido de dos maneras. Las semanas son un ejemplo:

| Fin de la semana | Por capas | Por porciones |
|---:|---|---|
| 1 | Todas las tablas | Ver cuántas unidades hay en cada almacén |
| 2 | Todas las reglas | Registrar una entrada y una salida, y rechazar la lámpara 26 |
| 3 | Todas las rutas | Mover unidades entre almacenes |
| 4 | Todas las pruebas | Apartar unidades |

## Resultados esperados

Imagina que Marina dice en la primera demostración: "también necesito ver los productos que están en cero". Por porciones, lo dice al final de la semana 1, y cambia una consulta. Por capas, lo dice al final de la semana 3, y el cambio atraviesa todo lo construido.

Ahora imagina que la semana 4 no existe. Por porciones, la tienda sigue apartando unidades a mano, como hoy, y usa el resto. Por capas, recibe un servicio sin pruebas.

## Errores comunes

Llamar porción a una capa: "las tablas de reservas" no muestra nada a Marina. Una porción demasiado grande: "movimientos, transferencias y reservas" son tres, y la "y" la delata. Dejar la prueba para una porción final: la porción solo está lista cuando pasan sus ejemplos de aceptación. Empezar por la porción más fácil porque da una buena sensación: el mayor riesgo sigue escondido.

## Seguridad

Una porción que funciona invita a alguien a usarla. Hasta que llegue el inicio de sesión, quien alcance el servicio puede cambiar los números. Muestra las primeras porciones en tu equipo, con datos inventados, y di por qué todavía no están listas para la tienda.

## Actividad guiada

1. Un plan tiene cuatro pasos: "crear todas las tablas", "escribir el código de las reservas", "registrar una salida y rechazarla cuando no hay suficiente" y "escribir las pruebas". ¿Cuáles son porciones? Cambia los demás por porciones.
2. En `docs/plan.md`, escribe las porciones de Stockhouse, desde el primer inicio del servicio hasta la entrega. Para cada una: su orden, qué se puede mostrar y qué requisitos atiende. Comprueba que cada uno, de R1 a R7 y de Q1 a Q4, aparece una vez.
3. Elige dos porciones vecinas y explica, en una frase, por qué no pueden cambiar de lugar, o por qué sí.

Compara con la [respuesta](../answers/README.es.md#porciones-verticales).

## Resumen

Divide el trabajo por lo que se puede mostrar, no por las partes del código. Primero lo que las demás necesitan, después lo que tiene más riesgo. Si el tiempo se acaba, lo que está listo funciona.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Riesgos e incertidumbres](../risks-and-unknowns/README.es.md) · [Siguiente: Issues e hitos](../issues-and-milestones/README.es.md)
