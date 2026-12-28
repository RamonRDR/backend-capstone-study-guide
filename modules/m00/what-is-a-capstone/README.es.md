# Qué es un capstone

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Explicar qué añade un proyecto integrador a los ejercicios separados y qué no demuestra

## Prerrequisitos

Leer Python sencillo y saber qué son una API y una base de datos. No hace falta instalar nada para esta lección.

## Conceptos

En un ejercicio, alguien ya decidió qué construir, dónde va el código y cómo saber si está bien. Un capstone es un proyecto final que te entrega esas decisiones. Partes del pedido de un cliente y terminas con un servicio que otras personas pueden iniciar, usar y cuestionar.

| Los ejercicios separados entrenan | Un capstone añade |
|---|---|
| Una técnica, con un enunciado claro | Elegir la técnica a partir de un pedido poco claro |
| Código que empieza de cero cada vez | Código que debes cambiar el mes que viene |
| Una respuesta para comparar | Una decisión que explicar, con aquello a lo que renunciaste |

No lo demuestra todo. Un proyecto de una sola persona no muestra cómo trabajas en equipo durante meses, cómo se comporta el servicio con miles de usuarios reales, ni que conseguirás un empleo. Al presentarlo, di qué demuestra y también qué no. Eso hace que el resto sea más fácil de creer.

## Ejemplos

Dos personas describen el mismo proyecto a quien lo va a evaluar. La primera dice:

- "Hice una API de inventario profesional, escalable y segura con FastAPI y PostgreSQL."

La segunda dice:

- "El cliente vendía productos que no tenía, porque dos vendedores leían el mismo número. Hice una prueba que repite el problema con 20 peticiones al mismo tiempo. Falla en mi primera versión y pasa en la actual. Lo probé en una sola máquina."

## Resultados esperados

La primera descripción tiene adjetivos y nada que comprobar. La segunda tiene un problema, una decisión, una prueba que quien evalúa puede ejecutar y un límite. Construirás esa misma prueba en un módulo posterior de esta guía.

## Errores comunes

Empezar por la tecnología: "quiero usar colas" no es un problema de un cliente. Añadir funciones hasta el último día, y entonces nada queda terminado: un servicio pequeño que funciona y está explicado vale más. Copiar la versión terminada y presentarla como tuya: la primera pregunta sobre una decisión lo revela.

## Seguridad

Un proyecto que muestras a otras personas no debe contener datos reales. Usa empresas, personas y números inventados desde el primer día, porque quitar datos reales del historial de un repositorio después es difícil.

## Actividad guiada

Alguien escribió estas frases sobre su propio capstone. Para cada una, responde: ¿el proyecto lo demuestra, lo demuestra en parte o no lo demuestra? Di qué evidencia pedirías.

1. "Sé convertir un pedido poco claro en una lista de lo que se va a construir."
2. "El servicio soporta diez mil clientes."
3. "Trabajo bien en equipo."
4. "Cualquier persona puede iniciar el servicio con las instrucciones del repositorio."

Después, escribe una frase sobre lo que quieres que demuestre tu proyecto. Guárdala: la leerás de nuevo al final. Compara con la [respuesta](../answers/README.es.md#qué-es-un-capstone).

## Resumen

Un capstone entrena las decisiones que los ejercicios toman por ti, del pedido a la entrega. Demuestra lo que alguien puede comprobar, y nada más. Di las dos partes.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Comprobar si estás listo](../readiness-check/README.es.md)
