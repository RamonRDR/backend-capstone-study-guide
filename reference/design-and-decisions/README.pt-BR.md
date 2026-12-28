# Desenho e decisões

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Formatos curtos para decidir, escrever o motivo e revisar o desenho antes que ele vire código.

## Decision record

Guarda uma decisão, o que foi recusado e quanto ela custa. Responde "por que é assim?" meses depois.

**Sintaxe**

```text
# NUMBER. The decision in one sentence
Status: accepted, DATE
Context / Options / Decision / Consequences
```

**Exemplo**

```text
# 0002. Keep the balance beside its history
Context:      R2 asks for the balance at every sale, and R7 asks for an explanation of it.
Options:      only the balance; only the history; both
Decision:     both, changed in the same transaction
Consequences: the two can disagree, and queries/disagreements.sql finds it
```

**Cuidado:** Não reescreva uma página antiga quando a decisão muda. Escreva uma nova que diga qual página ela substitui.

**Aprenda:** [Registros de decisões](../../modules/m02/decision-records/README.pt-BR.md) · [Documentação](https://adr.github.io/)

## Alternatives table

Compara alternativas pelos mesmos requisitos, para que a escolha não dependa de gosto.

**Sintaxe**

```text
| Option | REQUIREMENT | REQUIREMENT | Cost |
```

**Exemplo**

```text
| Option | R2: read the balance | R7: explain it | Cost |
| Only the balance | Fast | No | A wrong number has no explanation |
| Only the history | Slower with each row | Yes | There is no row to lock |
| Both | Fast | Yes | The two can disagree |
```

**Cuidado:** Uma alternativa que ninguém escolheria não prova nada. Compare pelo menos duas que poderiam vencer de verdade.

**Aprenda:** [Escolher entre alternativas](../../modules/m02/choosing-between-options/README.pt-BR.md) · [Documentação](https://adr.github.io/madr/)

## Data dictionary

Dá um só nome a cada ideia, o mesmo no código, no banco e na API.

**Sintaxe**

```text
| Name | Meaning | Not called |
```

**Exemplo**

```text
| balance | How many units of one product are in one warehouse now | stock, amount |
| movement | One change of a balance: positive when units enter, negative when they leave | transaction, operation |
```

**Cuidado:** Dois nomes para uma ideia viram duas colunas. A coluna "Not called" evita isso cedo.

**Aprenda:** [Dar nome ao domínio](../../modules/m02/naming-the-domain/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/sql-comment.html)

## Layer rule

Diz qual arquivo pode importar qual biblioteca. Um teste lê os imports, e assim a regra não depende da memória.

**Sintaxe**

```python
FORBIDDEN = {"FILE.py": {"MODULE", "MODULE"}}
```

**Exemplo**

```python
# tests/test_layers.py, shortened
DATABASE = {"sqlalchemy", "psycopg", "app.models"}
FORBIDDEN = {
    "routes.py": DATABASE,
    "rules.py": WEB | DATABASE | {"app"},
}
```

**Cuidado:** Um arquivo novo sem uma linha na tabela escaparia. Outro teste compara a tabela com a pasta `app`.

**Aprenda:** [Camadas e dependências](../../modules/m02/layers-and-dependencies/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/ast.html#ast.walk)

## Diagram as text

Desenha as partes e a direção delas em um arquivo que o Git consegue comparar. O GitHub mostra um desenho quando o texto está em um bloco da linguagem `mermaid`.

**Sintaxe**

```text
flowchart LR
    PART --> PART
```

**Exemplo**

```text
flowchart LR
    routes.py --> stock.py
    stock.py --> rules.py
    stock.py --> database.py
    database.py --> PostgreSQL
```

**Cuidado:** Nenhum teste verifica um desenho. Mantenha só as partes que mudam pouco e deixe a regra de camadas provar o resto.

**Aprenda:** [Camadas e dependências](../../modules/m02/layers-and-dependencies/README.pt-BR.md) · [Documentação](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams)

## Resource and operation

Transforma uma ação da loja em um método, um endereço, um status de sucesso e as recusas.

**Sintaxe**

```text
| METHOD /resource | Success | Refusals |
```

**Exemplo**

```text
| GET /products/{sku}/balances | 200 | 404, 422 |
| POST /transfers | 201 | 404, 409, 422 |
| POST /reservations/{id}/deliver | 200 | 404, 409, 422 |
```

**Cuidado:** Uma transferência é uma operação só. Se o cliente tivesse de enviar duas movimentações, só uma delas poderia chegar.

**Aprenda:** [Recursos e operações](../../modules/m02/resources-and-operations/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9110.html#section-9)

## Design walkthrough

Encontra buracos antes do código. Você faz o papel do computador com números reais e usa só o que está escrito.

**Sintaxe**

```text
1. Write the state before.
2. Send the operation and follow each step.
3. Write the state after, and compare it with the expected one.
```

**Exemplo**

```text
Before: North has 25 lamps, 20 of them set aside
Send:   POST /movements, a sale of 10
Expect: 409, 5 available, and nothing changes
Hole:   the steps compared 10 with the 25 of the balance
```

**Cuidado:** Quando você tiver de dizer "é óbvio", pare: você achou algo que ninguém escreveu. Percorra também as recusas.

**Aprenda:** [Revisar o desenho](../../modules/m02/reviewing-the-design/README.pt-BR.md) · [Documentação](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews)

## contract.json

Guarda o contrato que foi prometido aos clientes. O código de hoje é comparado com ele.

**Sintaxe**

```bash
python tools/contract.py        # compare
python tools/contract.py save   # promise the contract of today
```

**Exemplo**

```text
python tools/contract.py
0 breaking change(s).
```

**Cuidado:** `save` aceita tudo, até uma mudança que quebra clientes. Compare primeiro e leia a diferença na revisão.

**Aprenda:** [Contrato e compatibilidade](../../modules/m02/contract-and-compatibility/README.pt-BR.md) · [Documentação](https://fastapi.tiangolo.com/how-to/extending-openapi/)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Requisitos e issues](../requirements-and-issues/README.pt-BR.md) · [Próxima: Convenções da API](../api-conventions/README.pt-BR.md)
