# Issues e hitos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escribir issues que se puedan empezar sin una conversación y agruparlas en hitos

## Prerrequisitos

[Porciones verticales](../vertical-slices/README.es.md). GitHub es opcional aquí. Para conocer sus pantallas, mira [issues, labels, milestones y projects](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/github/03-issues-and-planning/README.es.md).

## Conceptos

Una porción todavía es demasiado grande para empezarla un martes por la noche. Una **issue** es un pedazo de ella, escrito para que alguien pueda empezar. La prueba es simple: ¿una persona que no estuvo en la conversación podría empezar hoy y saber cuándo parar? Esa persona puedes ser tú, dentro de tres semanas.

Cuatro partes bastan:

- **Título:** el resultado, no la actividad. "Rechazar una salida mayor que lo disponible", no "trabajar en las salidas".
- **Por qué:** el requisito y una frase de contexto.
- **Lista cuando:** unas pocas comprobaciones de sí o no, sacadas de los ejemplos de aceptación.
- **Fuera de aquí:** lo que una persona cuidadosa podría añadir, y no debería.

No escribas el código en la issue. Si ya sabes cómo hacerlo, una pista basta. Y escribe solo las issues del próximo hito: las de 0.6 cambiarán antes de que llegues. Para ellas, por ahora, la porción en el plan basta.

Un **hito** agrupa las issues que forman una versión. Termina cuando la versión se puede mostrar, no cuando la mayoría de las issues están cerradas: nueve de diez cerradas todavía puede significar que nada funciona.

## Ejemplos

Alguien escribió esta issue con prisa:

```markdown
# Withdrawals

Do the withdrawals like Marina said. Take care with the stock problem!
```

El mismo trabajo, para el hito 0.3, en una versión que se puede empezar:

```markdown
# Refuse a withdrawal beyond the available units

Milestone: 0.3. Requirement: R3.

## Why
Last month the shop sold 12 lamps that it did not have.

## Ready when
- [ ] With 25 lamps in North, a withdrawal of 25 is accepted and leaves 0.
- [ ] With 25 lamps in North, a withdrawal of 26 is refused.
- [ ] The refusal says how many units are available.
- [ ] After a refusal, the balance and the history are the same as before.

## Not here
Simultaneous withdrawals (Q1) have their own issue. 0.3 is not delivered without it.
```

## Resultados esperados

Lee las dos como una persona nueva en el equipo. La primera exige al menos tres preguntas: ¿qué dijo Marina, qué problema es ese y cuándo está lista? La segunda las responde. También evita una sorpresa: dice que falta Q1, adónde fue y que 0.3 no puede salir sin él.

Escribirla lleva unos minutos. Ese es el costo, y vale la pena cuando el trabajo lleva horas. Para un error de ortografía, el título basta.

## Errores comunes

"Mejorar", "trabajar en" y "tener cuidado" en un título: nadie sabe cuándo termina. Una issue que lleva más de dos o tres días: divídela por resultado, no por archivo. Copiar el requisito entero: escribe su ID, para que haya un solo lugar que cambiar. Cerrar una issue porque el código está escrito: ciérrala cuando se haya visto cada comprobación.

## Seguridad

En un repositorio público, cualquier persona puede leer las issues. No pegues una dirección con contraseña, un cliente real ni un log que no leíste. Si encuentras un problema de seguridad en un proyecto real, no abras una issue pública. Busca antes su política de seguridad.

## Actividad guiada

1. Haz una lista de lo que tendrías que preguntar antes de empezar esta issue:

```markdown
# Improve the sample data

Add more products and make it work when we run it again.
```

2. Escribe tres issues para el hito 0.2, que es la porción 2 del plan: las tablas, los datos de ejemplo y las respuestas a las preguntas de Marina. Usa las cuatro partes. Guárdalas en `docs/issues`, un archivo Markdown para cada una, o ábrelas en GitHub en un milestone llamado 0.2.
3. Lee cada una como una persona que nunca habló con Marina. Marca la primera palabra sobre la que tendrías que preguntar, y corrígela.

Compara con la [respuesta](../answers/README.es.md#issues-e-hitos).

## Resumen

Una issue está lista para empezar cuando alguien de fuera sabe por qué existe, cuándo termina y qué no forma parte de ella. Agrupa las issues por una versión que se pueda mostrar, y escribe solo las próximas.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Porciones verticales](../vertical-slices/README.es.md) · [Siguiente: Estimar y replanificar](../estimating-and-replanning/README.es.md)
