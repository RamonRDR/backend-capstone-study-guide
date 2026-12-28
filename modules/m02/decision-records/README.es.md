# Registros de decisiones

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Registrar una decisión con contexto, alternativas y consecuencias en una página

## Prerrequisitos

[Elegir entre alternativas](../choosing-between-options/README.es.md), con la comparación del saldo a mano, y el `DECISIONS.md` que escribiste en M00.

## Conceptos

El código muestra lo que hiciste. Nunca muestra lo que rechazaste, ni por qué. En seis meses, alguien preguntará "¿por qué el saldo está guardado dos veces?" y puede borrar uno para limpiar. Un registro de decisión responde antes de la pregunta.

Es una página, en `docs/decisions/`, con un número que nunca se vuelve a usar y cinco partes:

- **Estado:** propuesta, aceptada o reemplazada, con la fecha.
- **Contexto:** lo que era verdad ese día y obligó a elegir.
- **Alternativas:** las reales, cada una con su lado bueno y su lado malo.
- **Decisión:** la elegida, en una o dos frases.
- **Consecuencias:** qué se vuelve más fácil, qué se vuelve más difícil y cuándo mirar de nuevo.

Una página aceptada no se reescribe cuando cambias de idea. Escribes una página nueva, con el siguiente número, que dice a cuál reemplaza. En la antigua solo cambia el estado. Así se conserva el historial de los motivos, como el historial de un saldo.

No toda elección merece una página. Usa una cuando la elección es cara de deshacer o cuando quien lee preguntaría "¿por qué?". Para las pequeñas, bastan las tres líneas de M00.

## Ejemplos

Crea la carpeta y mueve tu nota corta a ella. Estos comandos funcionan en Bash y en PowerShell:

```bash
mkdir docs/decisions
git mv DECISIONS.md docs/decisions/README.md
```

El `README.md` se convierte en el índice. Escribe la lista de páginas al principio y deja la nota debajo. Si quieres, convierte cada nombre de archivo en un enlace:

```markdown
# Decisions

One page each, never deleted. When a decision changes, the new page says which one it replaces.

- 0001-one-direction-between-layers.md: Dependencies go in one direction

# Small choices

## Spaces around the database address are ignored

- Other option: refuse the address with an error.
- Reason: a space at the end is invisible, and it is never part of a valid address.
```

Ahora la primera página, `0001-one-direction-between-layers.md`, sobre la regla que ya pruebas. Completa este formulario en el idioma de tu equipo:

```markdown
# 0001. Dependencies go in one direction

**Status:** accepted, 2026-12-28

## Context

## Options

## Decision

## Consequences
```

## Resultados esperados

Esto es lo que dice la página terminada de la guía:

| Parte | Contenido |
|---|---|
| Contexto | Los archivos son pequeños y van a crecer. Si todos pueden importar a todos, un cambio de la base de datos llega a las rutas |
| Alternativas | Un archivo para todo: rápido hoy, difícil de probar después. Carpetas por función: bueno para mucha gente, demasiado para una persona. Archivos por responsabilidad, con una regla |
| Decisión | La tercera, con la regla de cada archivo |
| Consecuencias | Una prueba falla cuando un import rompe la regla. Una función sencilla toca dos o tres archivos. Si un archivo pasa de unas 300 líneas, mirar de nuevo la segunda alternativa |

La última frase es la más útil para el futuro: dice qué haría que esta decisión estuviera equivocada.

## Errores comunes

Escribir la página semanas después: recuerdas la ganadora y olvidas los motivos. Listar solo ventajas: una decisión sin precio no fue una decisión. Escribir diez páginas en un día, sobre nombres de variables: nadie leerá la que importa.

## Seguridad

Las páginas entran en el repositorio, y tal vez el repositorio se haga público. Escribe el motivo, pero no contraseñas, direcciones internas ni debilidades conocidas que siguen abiertas. Escribe sobre la elección y no sobre la persona que no estuvo de acuerdo.

## Actividad guiada

1. Escribe `0002-balance-beside-its-history.md` a partir de la comparación de la lección anterior y añádela al índice. No abras la página de la guía antes de terminar.
2. Imagina que pasó un año. Tres personas trabajan en Stockhouse, `main.py` tiene 700 líneas y deciden usar una carpeta para cada función. La última página es la 0008. ¿Qué archivos creas o cambias, y qué cambia en cada uno? Solo descríbelo, sin hacerlo.

Haz el commit de las páginas y compara con la [respuesta](../answers/README.es.md#registros-de-decisiones).

## Resumen

Una página para cada elección cara: contexto, alternativas, decisión y precio. Una página antigua se reemplaza, nunca se reescribe.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Elegir entre alternativas](../choosing-between-options/README.es.md) · [Siguiente: Recursos y operaciones](../resources-and-operations/README.es.md)
