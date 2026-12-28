# Requisitos e issues

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Como transformar o que o cliente diz em trabalho que alguém consegue começar e terminar.

## Fact, wish, doubt

Separa uma mensagem do cliente antes de você planejar qualquer coisa. Uma frase pode ir para mais de um grupo.

**Sintaxe**

```text
Fact:  something that happened, and that someone could show
Wish:  what the client wants to be different
Doubt: what allows two different readings
```

**Exemplo**

```text
Fact:  "Last month we sold 12 lamps that we did not have."
Wish:  "It would be nice to have an app with charts."
Doubt: What does she want to decide with the charts?
```

**Cuidado:** Não responda a uma dúvida por conta própria e em silêncio. Se duas respostas levam a dois serviços diferentes, pergunte ao cliente.

**Aprenda:** [O cliente e o pedido](../../modules/m00/the-client-and-the-request/README.pt-BR.md) · [Documentação](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/managing-labels)

## Requirement with an ID

Diz o que o serviço precisa fazer, em uma linha que outra pessoa consegue verificar. Testes, issues e decisões apontam para o ID.

**Sintaxe**

```text
| ID | Requirement | Origin or check |
```

**Exemplo**

```text
| R3 | Record entries and withdrawals, and never let a balance go below zero | From sentence 3 |
| Q2 | A repeated request changes the stock once | An automated test |
```

**Cuidado:** "Rápido" e "moderno" não podem ser verificados. Encontre a preocupação por trás da palavra ou deixe-a de fora.

**Aprenda:** [Escrever requisitos](../../modules/m01/requirements/README.pt-BR.md) · [Documentação](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-tables)

## Non-goal

Registra algo razoável que fica fora da versão, para que ninguém descubra isso no dia da entrega.

**Sintaxe**

```text
| What | Why | When to look at it again |
```

**Exemplo**

```text
| App and charts | The decision behind them is what to buy, and a list answers it | After the first month of use |
```

**Cuidado:** "Depois" não é um momento. Escreva um sinal que alguém consiga perceber e avise o cliente cedo.

**Aprenda:** [Escopo e o que fica fora](../../modules/m01/scope-and-non-goals/README.pt-BR.md) · [Documentação](https://docs.github.com/en/issues/tracking-your-work-with-issues/administering-issues/closing-an-issue)

## Acceptance example

Mostra uma regra com números reais: o estado antes, uma ação e o resultado esperado. Cada exemplo pode virar um teste.

**Sintaxe**

```text
| Before | Action | Expected |
```

**Exemplo**

```text
| North has 25 lamps | Withdraw 25 | Accepted. North has 0 |
| North has 25 lamps | Withdraw 26 | Refused, and the answer says that 25 are available. North still has 25 |
```

**Cuidado:** "Recusada" é só metade do resultado. Diga também o que a recusa deixa igual.

**Aprenda:** [Critérios de aceite](../../modules/m01/acceptance-criteria/README.pt-BR.md) · [Documentação](https://docs.pytest.org/en/stable/explanation/anatomy.html)

## Risk line

Dá nome a algo que pode acontecer, ao que isso custaria e ao que você vai fazer. O mais caro é testado primeiro.

**Sintaxe**

```text
| Risk | Chance | Loss | Answer |
```

**Exemplo**

```text
| Two simultaneous sales pass through the same units | High: it already happened | High | An experiment in the first week, and the test of Q1 |
```

**Cuidado:** "Tomar cuidado" não é uma resposta. Escreva uma ação e o momento em que ela acontece.

**Aprenda:** [Riscos e incertezas](../../modules/m01/risks-and-unknowns/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

## Vertical slice

Entrega uma coisa pequena, da requisição até o banco, para que o cliente possa experimentar.

**Sintaxe**

```text
| Order | What can be shown | Requirements | Milestone |
```

**Exemplo**

```text
| 3 | Record an entry and a withdrawal | R3, Q1 | 0.3 |
| 4 | Transfer between warehouses | R4 | 0.3 |
```

**Cuidado:** "Criar todas as tabelas" é uma camada, não uma fatia: ninguém consegue experimentar.

**Aprenda:** [Fatias verticais](../../modules/m01/vertical-slices/README.pt-BR.md) · [Documentação](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)

## Issue text

Descreve uma parte do trabalho para que alguém que não esteve na conversa consiga começar e saiba quando parar.

**Sintaxe**

```text
Title:      the result
Why:        the requirement and one sentence of context
Ready when: checks with yes or no
Not here:   what someone might add, and should not
```

**Exemplo**

```text
Title:      Refuse a withdrawal beyond the available units
Why:        R3. Two sellers sold 12 lamps that did not exist.
Ready when: withdrawing 26 of 25 is refused, the answer says 25, and the history does not change
Not here:   simultaneous sales (Q1)
```

**Cuidado:** Uma issue pública fica aberta para qualquer pessoa. Deixe de fora senhas, nomes reais e logs que você não leu.

**Aprenda:** [Issues e marcos](../../modules/m01/issues-and-milestones/README.pt-BR.md) · [Documentação](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-an-issue)

## Estimate and replanning note

Guarda a primeira faixa ao lado do tempo real e do motivo da diferença. A próxima estimativa parte desse motivo.

**Sintaxe**

```text
| Slice | First estimate | Real | What we learned |
```

**Exemplo**

```text
Hours, as an example:
| 2 | 6 to 12 | 14 | The index and the check of the history were not in the estimate |
| 3 | 6 to 10 | | Changed to 8 to 14 after slice 2 |
```

**Cuidado:** Nunca apague o primeiro número. Quando o trabalho não cabe, corte escopo com o cliente, e não testes em silêncio.

**Aprenda:** [Estimar e replanejar](../../modules/m01/estimating-and-replanning/README.pt-BR.md) · [Documentação](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Próxima: Desenho e decisões](../design-and-decisions/README.pt-BR.md)
