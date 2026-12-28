# M02: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Dar nome ao domínio

1. Esta é uma boa página, e as próximas aulas usam os nomes dela. Se você escolheu outros, troque agora, porque hoje é o dia mais barato para isso:

| Nome | Significado | Não usar |
|---|---|---|
| `product` | Um tipo de coisa que a Lumen vende (produto). O `sku` nunca muda | `item`, `article` |
| `warehouse` | Um lugar com contagem própria (depósito). O `code` nunca muda | `store`, `depot` |
| `movement` | Uma mudança de um saldo (movimentação): positiva quando unidades entram, negativa quando saem | `transaction`, `operation` |
| `reason` | Por que a movimentação aconteceu (motivo): `purchase`, `sale` ou `correction` | `type`, `kind` |
| `reservation` | Unidades separadas para um cliente (reserva). Continuam no saldo e não estão disponíveis | `hold`, `order` |

2. As correções:

- **a.** Duas palavras para uma ideia. Use `warehouse` nos dois.
- **b.** Uma palavra para duas ideias. A coluna é o saldo, 25, e o erro mostra o que ainda pode ser vendido, 5. Os nomes são `balances.quantity` e `available`.
- **c.** Está certa: a mesma palavra nos dois lugares.
- **d.** Uma palavra para duas ideias: o código da Lumen e o código do fornecedor. O `sku` nunca muda. Se um dia o código do fornecedor for necessário, ele ganha um nome próprio.

Uma boa página tem uma frase para cada nome que Marina poderia confirmar, nenhum par de linhas com o mesmo significado, os nomes recusados e nada que nenhum requisito use. A versão do guia, em inglês, está em [domain.md](../../../stockhouse/0.2/docs/domain.md).

[Voltar para a aula](../naming-the-domain/README.pt-BR.md)

## Camadas e dependências

1. Percebe: `settings.py` falha, com `app.database` na lista.
2. Percebe. `ast.walk` percorre o arquivo inteiro, inclusive dentro das funções, então esconder um import não adianta.
3. Não percebe, e os 13 testes passam. Em `from app import database`, o módulo é `app`, e `database` é só o nome importado. A função registra o primeiro e ignora o segundo. O conserto é uma linha a mais, depois de `found.add(node.module)`:

```python
            found.update(f"{node.module}.{alias.name}" for alias in node.names)
```

Agora a terceira mudança falha, e o seu código de verdade passa:

```text
E       AssertionError: assert ['app.database'] == []
1 failed, 12 passed in 0.19s
13 passed in 0.19s
```

Mantenha essa linha. No M03 você vai acrescentar um arquivo e a regra dele à lista, e o resto do teste fica como está.

A última pergunta: não. A rota usaria o banco sem importar nada, então o teste passa e a regra é quebrada na intenção. Uma verificação de imports encontra o acidente comum, não todos os casos. O resto fica para quem revisa a mudança. Uma boa mensagem de commit é "test: check the direction of the imports".

[Voltar para a aula](../layers-and-dependencies/README.pt-BR.md)

## Escolher entre alternativas

Uma boa comparação:

| Requisito | A. Subtrair na hora | B. Registrar uma reserva |
|---|---|---|
| R2, unidades em cada depósito | Diz 5, e quem conta a prateleira encontra 25 | Diz 25, como na prateleira |
| R3, nunca abaixo de zero | Simples: comparar com um número | A venda precisa olhar também as reservas abertas |
| R5, liberar ou entregar | Outra coisa precisa lembrar que essas 20 estão esperando | A reserva lembra |
| R7, explicar com o histórico | Mostra -20 e +20 para lâmpadas que nunca saíram do lugar | Mostra só o que entrou ou saiu de verdade |
| Custo de mudar depois | Alto: é preciso descobrir que linhas antigas eram reservas | Baixo: as reservas já estão separadas |

O guia escolhe a B, e o seu `docs/domain.md` já diz isso: unidades reservadas continuam no saldo e não estão disponíveis. O que ela dificulta: toda saída precisa se lembrar das reservas. Se uma esquecer, vende lâmpadas que foram prometidas. Lembre disso na última aula do módulo.

A sua resposta é boa se cada célula diz um fato sobre o Stockhouse e não só "bom" ou "ruim", se a A recebeu a vantagem real que tem no R3 e se você escreveu o preço da sua escolha. Escolher a A com esses fatos na página é possível. Escolher sem a linha do R7, não.

[Voltar para a aula](../choosing-between-options/README.pt-BR.md)

## Registros de decisões

1. Um exemplo do conteúdo, que o guia tem em inglês na [0002](../../../stockhouse/0.2/docs/decisions/0002-balance-beside-its-history.md):

- **Contexto:** o R2 pede o saldo a cada venda, o R7 pede a explicação dele, e o Q1 precisa de algo que uma transação consiga travar.
- **Alternativas:** só o saldo, rápido e sem explicação; só o histórico, que não tem como discordar de si mesmo, mas fica mais lento de ler a cada mês e não tem linha para travar; os dois, mudados na mesma transação.
- **Decisão:** os dois. O histórico é a verdade, e o saldo é a soma dele, já pronta.
- **Consequências:** os dois podem discordar, então uma consulta procura por isso. Ninguém edita uma movimentação: um erro ganha uma nova, com o motivo `correction`.

A sua página é boa se alguém que não estava lá consegue dizer o que você recusou e por quê, se cita requisitos pelo número, se traz pelo menos uma consequência ruim e se cabe em uma ou duas telas.

2. Quatro lugares mudam, no mesmo pull request ou commit:

- Uma página nova 0009, com o contexto novo: três pessoas e 700 linhas. Ela diz que substitui a 0001.
- Na página 0001, só o estado: substituída pela 0009. Os motivos ficam, porque estavam certos para aquele dia.
- O índice ganha uma linha.
- `tests/test_layers.py` ganha a regra nova. Um teste que continua conferindo a decisão antiga falharia ou, pior, não conferiria nada.

[Voltar para a aula](../decision-records/README.pt-BR.md)

## Recursos e operações

As operações do guia, além de `/health` e `/ready`, que já existem:

| Operação | Sucesso | Recusas |
|---|---|---|
| `GET /products` | 200 | |
| `GET /products/{sku}/balances` | 200 | 404 |
| `GET /products/{sku}/movements` | 200 | 404 |
| `POST /movements` | 201 | 404, 409, 422 |
| `POST /transfers` | 201 | 404, 409, 422 |
| `POST /reservations` | 201 | 404, 409, 422 |
| `POST /reservations/{id}/release` | 200 | 404, 409 |
| `POST /reservations/{id}/deliver` | 200 | 404, 409 |

As escolhas por trás da tabela:

- Um produto sem unidades em nenhum depósito é um 200 sem nada para somar. Um código que não existe é um 404. São fatos diferentes.
- A transferência é uma operação só. Se o cliente enviasse duas movimentações e perdesse a rede depois da primeira, 10 lâmpadas sumiriam, e o R4 diz que os dois lados mudam ou nenhum muda.
- Liberar e entregar são ações com nome, porque uma reserva pode terminar de dois jeitos. `DELETE` não diria qual deles, e o registro precisa ficar. O 409 é para uma reserva que já foi encerrada.
- A correção não precisa de uma operação nova. É uma movimentação com o motivo `correction`, e o M05 limita quem pode enviá-la.

A sua tabela é boa se cada requisito do R2 ao R7 aponta para uma operação, se toda operação vem de um requisito e se nenhum cliente precisa calcular um saldo.

[Voltar para a aula](../resources-and-operations/README.pt-BR.md)

## Um só formato de erro

Com o erro do exemplo, o guia tem quatro tipos:

| Caso | `type` | Status | O que o cliente pode fazer |
|---|---|---:|---|
| 1 | `/problems/not-found` | 404 | Conferir o código |
| 2 | `/problems/invalid-request` | 422 | Corrigir os campos listados em `errors` |
| 3 | `/problems/reservation-closed` | 409 | Ler a reserva de novo |
| Exemplo | `/problems/not-enough-units` | 409 | Oferecer a quantidade de `available` |

O caso 2 precisa de um campo extra, `errors`, com o nome de cada campo errado, porque um formulário precisa marcar a caixa certa. Os casos 1 e 3 não precisam: o cliente já sabe que código enviou. O exemplo e o caso 3 têm o mesmo status 409 e pedem passos diferentes, e por isso só o status não basta.

O `title` mais simpático não quebra ninguém que seguiu o contrato, se a sua página diz que os textos podem mudar. Escreva essa frase lá. Renomear `available` quebra todo cliente que lê o campo, mesmo que uma pessoa entenda as duas palavras.

A sua seção é boa se um programa consegue escolher o próximo passo em cada caso sem ler uma frase. Os tipos do guia começam com `/`, e isso é permitido. A RFC recomenda um endereço completo quando possível, e ele não precisa abrir uma página.

[Voltar para a aula](../one-error-format/README.pt-BR.md)

## Contrato e compatibilidade

1. Compatível. O cliente antigo ignora o campo.
2. Compatível. O cliente antigo não envia o campo, e isso continua válido.
3. Quebra. A mesma requisição que funcionava ontem agora recebe 422.
4. Quebra, e difícil de ver: o formato é idêntico e o status é 200, mas um cliente que soma as linhas chega a um saldo errado. Por isso uma lista que vai crescer precisa de limite desde a primeira versão.
5. Depende do que o contrato dizia. O status 409 já estava anunciado para essa operação. Se a página manda tratar um `type` desconhecido pelo status, é compatível. Se a página diz que a lista de tipos está completa, quebra.

Uma boa seção: "Operações novas, campos opcionais novos e campos novos em uma resposta são compatíveis. Os clientes ignoram o que não conhecem e tratam um `type` desconhecido pelo status. Remover, renomear, exigir ou dar outro significado quebra o contrato. Antes da 1.0, uma quebra ganha uma linha no changelog. Depois da 1.0, ela vai para `/v2`, ao lado do endereço antigo."

Para a mudança 3, pergunte antes se ele precisa mesmo ser obrigatório. Muitas vezes o servidor pode aceitar a falta da nota e registrar que ela falta, o que não quebra ninguém. Se precisar, o campo obrigatório vai só para `/v2`, e o endereço antigo continua sem ele por um prazo que você anuncia.

[Voltar para a aula](../contract-and-compatibility/README.pt-BR.md)

## Revisar o desenho

1. O percurso, com os passos como estavam escritos:

| Exemplo | Resultado dos passos | Como esperado? |
|---|---|---|
| Retirar 10 de 25 | 201, saldo 15, uma linha de -10 | Sim |
| Retirar 25 de 25 | 201, saldo 0, porque 25 não é maior que 25 | Sim |
| Retirar 26 de 25 | 409, disponível 25, nada muda | Sim |
| Retirar 10 de 25, com 20 separadas | 201, saldo 15, e 20 unidades estão prometidas | Não: precisa ser recusada, com 5 disponíveis |
| Retirar 0 ou -5 | 422, nada muda | Sim |
| 20 vendedores, 5 lâmpadas | Um de cada vez por causa da trava: 5 aceitas, 15 recusadas, saldo 0 | Sim |

2. O quarto. O passo 4 compara com o saldo, e precisa comparar com o que está disponível. A resposta estava em `docs/domain.md`: unidades separadas continuam no saldo e não estão disponíveis. Três exemplos passaram antes dele, então uma revisão que para nos primeiros acertos não encontra nada. Os passos corrigidos:

```text
3. Lock the row of the balance and read it. Add up the open reservations of
   this product in this warehouse. Available is the balance minus that sum.
4. If the quantity is greater than what is available: 409, not-enough-units,
   with that number in the field "available".
```

3. Precisa travar a mesma linha do saldo antes de conferir o que está disponível. Assim um dos dois espera e vê o resultado do outro. Se a venda vem primeiro, restam 15, e separar 20 é recusado. Se a reserva vem primeiro, 5 estão disponíveis, e a venda é recusada. Sem a mesma trava, os dois leem 25 e os dois passam, que é o problema de Marina de novo com outro nome. O M04 mostra como escrever a trava e a prova com um teste.

A sua revisão é boa se cada exemplo tem um estado de antes e de depois com números, se todo buraco virou uma frase escrita ou uma pergunta aberta com um prazo, e se outra pessoa conseguiria repetir o percurso só com as suas páginas.

[Voltar para a aula](../reviewing-the-design/README.pt-BR.md)
