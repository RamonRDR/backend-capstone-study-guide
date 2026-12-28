# Requisitos e issues

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Cómo convertir lo que dice el cliente en trabajo que alguien puede empezar y terminar.

## Fact, wish, doubt

Clasifica un mensaje del cliente antes de que planifiques algo. Una frase puede ir a más de un grupo.

**Sintaxis**

```text
Fact:  something that happened, and that someone could show
Wish:  what the client wants to be different
Doubt: what allows two different readings
```

**Ejemplo**

```text
Fact:  "Last month we sold 12 lamps that we did not have."
Wish:  "It would be nice to have an app with charts."
Doubt: What does she want to decide with the charts?
```

**Cuidado:** No respondas una duda por tu cuenta y en silencio. Si dos respuestas llevan a dos servicios diferentes, pregunta al cliente.

**Aprende:** [El cliente y el pedido](../../modules/m00/the-client-and-the-request/README.es.md) · [Documentación](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/managing-labels)

## Requirement with an ID

Dice qué debe hacer el servicio, en una línea que otra persona puede comprobar. Las pruebas, las issues y las decisiones apuntan al ID.

**Sintaxis**

```text
| ID | Requirement | Origin or check |
```

**Ejemplo**

```text
| R3 | Record entries and withdrawals, and never let a balance go below zero | From sentence 3 |
| Q2 | A repeated request changes the stock once | An automated test |
```

**Cuidado:** "Rápido" y "moderno" no se pueden comprobar. Encuentra la preocupación detrás de la palabra o déjala fuera.

**Aprende:** [Escribir requisitos](../../modules/m01/requirements/README.es.md) · [Documentación](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-tables)

## Non-goal

Registra algo razonable que queda fuera de la versión, para que nadie lo descubra el día de la entrega.

**Sintaxis**

```text
| What | Why | When to look at it again |
```

**Ejemplo**

```text
| App and charts | The decision behind them is what to buy, and a list answers it | After the first month of use |
```

**Cuidado:** "Después" no es un momento. Escribe una señal que alguien pueda notar y avisa al cliente pronto.

**Aprende:** [Alcance y lo que queda fuera](../../modules/m01/scope-and-non-goals/README.es.md) · [Documentación](https://docs.github.com/en/issues/tracking-your-work-with-issues/administering-issues/closing-an-issue)

## Acceptance example

Muestra una regla con números reales: el estado antes, una acción y el resultado esperado. Cada ejemplo puede convertirse en una prueba.

**Sintaxis**

```text
| Before | Action | Expected |
```

**Ejemplo**

```text
| North has 25 lamps | Withdraw 25 | Accepted. North has 0 |
| North has 25 lamps | Withdraw 26 | Refused, and the answer says that 25 are available. North still has 25 |
```

**Cuidado:** "Rechazada" es solo la mitad del resultado. Di también qué deja igual el rechazo.

**Aprende:** [Criterios de aceptación](../../modules/m01/acceptance-criteria/README.es.md) · [Documentación](https://docs.pytest.org/en/stable/explanation/anatomy.html)

## Risk line

Nombra algo que puede ocurrir, lo que costaría y lo que harás al respecto. El más caro se prueba primero.

**Sintaxis**

```text
| Risk | Chance | Loss | Answer |
```

**Ejemplo**

```text
| Two simultaneous sales pass through the same units | High: it already happened | High | An experiment in the first week, and the test of Q1 |
```

**Cuidado:** "Tener cuidado" no es una respuesta. Escribe una acción y el momento en que ocurre.

**Aprende:** [Riesgos e incertidumbres](../../modules/m01/risks-and-unknowns/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

## Vertical slice

Entrega una cosa pequeña, desde la petición hasta la base de datos, para que el cliente pueda probarla.

**Sintaxis**

```text
| Order | What can be shown | Requirements | Milestone |
```

**Ejemplo**

```text
| 3 | Record an entry and a withdrawal | R3, Q1 | 0.3 |
| 4 | Transfer between warehouses | R4 | 0.3 |
```

**Cuidado:** "Crear todas las tablas" es una capa, no una porción: nadie puede probarla.

**Aprende:** [Porciones verticales](../../modules/m01/vertical-slices/README.es.md) · [Documentación](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)

## Issue text

Describe una parte del trabajo para que alguien que no estuvo en la conversación pueda empezar y sepa cuándo parar.

**Sintaxis**

```text
Title:      the result
Why:        the requirement and one sentence of context
Ready when: checks with yes or no
Not here:   what someone might add, and should not
```

**Ejemplo**

```text
Title:      Refuse a withdrawal beyond the available units
Why:        R3. Two sellers sold 12 lamps that did not exist.
Ready when: withdrawing 26 of 25 is refused, the answer says 25, and the history does not change
Not here:   simultaneous sales (Q1)
```

**Cuidado:** Una issue pública está abierta a cualquier persona. Deja fuera contraseñas, nombres reales y logs que no leíste.

**Aprende:** [Issues e hitos](../../modules/m01/issues-and-milestones/README.es.md) · [Documentación](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-an-issue)

## Estimate and replanning note

Guarda el primer rango junto al tiempo real y el motivo de la diferencia. La siguiente estimación parte de ese motivo.

**Sintaxis**

```text
| Slice | First estimate | Real | What we learned |
```

**Ejemplo**

```text
Hours, as an example:
| 2 | 6 to 12 | 14 | The index and the check of the history were not in the estimate |
| 3 | 6 to 10 | | Changed to 8 to 14 after slice 2 |
```

**Cuidado:** Nunca borres el primer número. Cuando el trabajo no cabe, recorta alcance con el cliente, y no pruebas en silencio.

**Aprende:** [Estimar y replanificar](../../modules/m01/estimating-and-replanning/README.es.md) · [Documentación](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Siguiente: Diseño y decisiones](../design-and-decisions/README.es.md)
