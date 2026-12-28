# Diseño y decisiones

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Formatos cortos para decidir, escribir el motivo y revisar el diseño antes de que se convierta en código.

## Decision record

Guarda una decisión, lo que se rechazó y lo que cuesta. Responde "¿por qué es así?" meses después.

**Sintaxis**

```text
# NUMBER. The decision in one sentence
Status: accepted, DATE
Context / Options / Decision / Consequences
```

**Ejemplo**

```text
# 0002. Keep the balance beside its history
Context:      R2 asks for the balance at every sale, and R7 asks for an explanation of it.
Options:      only the balance; only the history; both
Decision:     both, changed in the same transaction
Consequences: the two can disagree, and queries/disagreements.sql finds it
```

**Cuidado:** No reescribas una página antigua cuando la decisión cambia. Escribe una nueva que diga qué página reemplaza.

**Aprende:** [Registros de decisiones](../../modules/m02/decision-records/README.es.md) · [Documentación](https://adr.github.io/)

## Alternatives table

Compara alternativas con los mismos requisitos, para que la elección no dependa del gusto.

**Sintaxis**

```text
| Option | REQUIREMENT | REQUIREMENT | Cost |
```

**Ejemplo**

```text
| Option | R2: read the balance | R7: explain it | Cost |
| Only the balance | Fast | No | A wrong number has no explanation |
| Only the history | Slower with each row | Yes | There is no row to lock |
| Both | Fast | Yes | The two can disagree |
```

**Cuidado:** Una alternativa que nadie elegiría no prueba nada. Compara al menos dos que podrían ganar de verdad.

**Aprende:** [Elegir entre alternativas](../../modules/m02/choosing-between-options/README.es.md) · [Documentación](https://adr.github.io/madr/)

## Data dictionary

Da un solo nombre a cada idea, el mismo en el código, en la base de datos y en la API.

**Sintaxis**

```text
| Name | Meaning | Not called |
```

**Ejemplo**

```text
| balance | How many units of one product are in one warehouse now | stock, amount |
| movement | One change of a balance: positive when units enter, negative when they leave | transaction, operation |
```

**Cuidado:** Dos nombres para una idea se convierten en dos columnas. La columna "Not called" lo evita pronto.

**Aprende:** [Nombrar el dominio](../../modules/m02/naming-the-domain/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/sql-comment.html)

## Layer rule

Dice qué archivo puede importar qué biblioteca. Una prueba lee los imports, y así la regla no depende de la memoria.

**Sintaxis**

```python
FORBIDDEN = {"FILE.py": {"MODULE", "MODULE"}}
```

**Ejemplo**

```python
# tests/test_layers.py, shortened
DATABASE = {"sqlalchemy", "psycopg", "app.models"}
FORBIDDEN = {
    "routes.py": DATABASE,
    "rules.py": WEB | DATABASE | {"app"},
}
```

**Cuidado:** Un archivo nuevo sin una línea en la tabla se escaparía. Otra prueba compara la tabla con la carpeta `app`.

**Aprende:** [Capas y dependencias](../../modules/m02/layers-and-dependencies/README.es.md) · [Documentación](https://docs.python.org/3/library/ast.html#ast.walk)

## Diagram as text

Dibuja las partes y su dirección en un archivo que Git puede comparar. GitHub muestra un dibujo cuando el texto está en un bloque del lenguaje `mermaid`.

**Sintaxis**

```text
flowchart LR
    PART --> PART
```

**Ejemplo**

```text
flowchart LR
    routes.py --> stock.py
    stock.py --> rules.py
    stock.py --> database.py
    database.py --> PostgreSQL
```

**Cuidado:** Ninguna prueba comprueba un dibujo. Mantén solo las partes que cambian poco y deja que la regla de capas pruebe el resto.

**Aprende:** [Capas y dependencias](../../modules/m02/layers-and-dependencies/README.es.md) · [Documentación](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)

## Resource and operation

Convierte una acción de la tienda en un método, una dirección, un código de éxito y sus rechazos.

**Sintaxis**

```text
| METHOD /resource | Success | Refusals |
```

**Ejemplo**

```text
| GET /products/{sku}/balances | 200 | 404, 422 |
| POST /transfers | 201 | 404, 409, 422 |
| POST /reservations/{id}/deliver | 200 | 404, 409, 422 |
```

**Cuidado:** Una transferencia es una sola operación. Si el cliente tuviera que enviar dos movimientos, solo uno de ellos podría llegar.

**Aprende:** [Recursos y operaciones](../../modules/m02/resources-and-operations/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9110.html#section-9)

## Design walkthrough

Encuentra huecos antes del código. Haces el papel de la computadora con números reales y usas solo lo que está escrito.

**Sintaxis**

```text
1. Write the state before.
2. Send the operation and follow each step.
3. Write the state after, and compare it with the expected one.
```

**Ejemplo**

```text
Before: North has 25 lamps, 20 of them set aside
Send:   POST /movements, a sale of 10
Expect: 409, 5 available, and nothing changes
Hole:   the steps compared 10 with the 25 of the balance
```

**Cuidado:** Cuando tengas que decir "es obvio", detente: encontraste algo que nadie escribió. Recorre también los rechazos.

**Aprende:** [Revisar el diseño](../../modules/m02/reviewing-the-design/README.es.md) · [Documentación](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews)

## contract.json

Guarda el contrato que se prometió a los clientes. El código de hoy se compara con él.

**Sintaxis**

```bash
python tools/contract.py        # compare
python tools/contract.py save   # promise the contract of today
```

**Ejemplo**

```text
python tools/contract.py
0 breaking change(s).
```

**Cuidado:** `save` acepta todo, también un cambio que rompe clientes. Compara primero y lee la diferencia en la revisión.

**Aprende:** [Contrato y compatibilidad](../../modules/m02/contract-and-compatibility/README.es.md) · [Documentación](https://fastapi.tiangolo.com/how-to/extending-openapi/)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Requisitos e issues](../requirements-and-issues/README.es.md) · [Siguiente: Convenciones de la API](../api-conventions/README.es.md)
