# Um plano de testes por risco

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escolher o nível de cada teste pelo risco que ele cobre e pelo custo

## Pré-requisitos

[Revisão básica de segurança](../../m05/basic-security-review/README.pt-BR.md), com o marco 0.4 em `my-stockhouse` e todos os testes dele passando.

## Conceitos

Os testes do Stockhouse vieram um a um, cada um com a sua fatia. Juntos são 150, e ninguém perguntou se são os testes certos. A quantidade de testes diz quanto foi escrito, não o que seria percebido. Neste módulo o serviço não muda. A suíte muda.

Comece pelo que custaria mais à Marina e faça duas perguntas sobre cada risco. Onde um teste precisa estar, no mínimo, para ver esse defeito? E quanto custa esse lugar?

| Nível | O que consegue ver | O que não consegue ver |
|---|---|---|
| A regra sozinha | Uma decisão errada, com os números recebidos | Se os números estavam certos |
| Pela API, com PostgreSQL | O caminho inteiro de uma requisição | Duas requisições que se encontram |
| Requisições simultâneas | Um bloqueio que falta | Qual linha está errada |
| Migrações com dados | Linhas que mudam ou somem | O comportamento do serviço |

Escolha o nível mais barato que consegue ver o defeito. Um mais caro também vê, mas é mais lento e diz menos sobre a causa.

## Exemplos

Primeiro, meça o preço de dois níveis na sua própria suíte:

```bash
python -m pytest -q
python -m pytest -q tests/test_rules.py
python -m pytest -q tests/test_stock.py --durations=6
```

Depois crie `docs/testing.md` com o primeiro risco do seu `docs/plan.md`:

```markdown
# Test plan

| Risk | Level of the test | File |
|---|---|---|
| Two sales pass through the same units | Simultaneous requests, with a real PostgreSQL | `test_stock.py` |
```

Este risco precisa do nível caro. A regra recebe 25 e decide bem, e uma requisição sozinha também funciona. O defeito só existe entre duas requisições, então nenhum teste mais barato consegue vê-lo.

## Resultados esperados

Executado no Linux com PostgreSQL 17 em Docker, encurtado:

```text
150 passed in 25.01s

19 passed in 0.02s

0.52s call     tests/test_stock.py::test_opposite_transfers_do_not_block_each_other
0.32s call     tests/test_stock.py::test_twenty_sellers_and_five_units
0.20s setup    tests/test_stock.py::test_a_sale_leaves_one_line_in_the_history
36 passed in 8.90s
```

Os seus tempos e contagens podem ser outros. Olhe a proporção: 19 casos das regras custam quase nada, e cada teste com o banco paga cerca de 0,2 s de `setup` antes de começar. Em uma execução completa aqui, os preparos somaram 16 s e os testes em si, 9 s. [Testar com o PostgreSQL](../testing-with-postgresql/README.pt-BR.md) reduz essa parte.

## Erros comuns

Testar tudo pela API porque "é o de verdade": a suíte fica lenta, e as pessoas param de executá-la. Testar tudo isolado porque é rápido: cada peça está certa, e falta o bloqueio. Escrever o plano a partir da lista de arquivos: `settings.py` recebe tanta atenção quanto o estoque. Ler a cobertura como nota: uma linha que foi executada não é um resultado que foi conferido.

## Segurança

A sua suíte cria e apaga um esquema, `stockhouse_tests`, no banco da variável `STOCKHOUSE_DATABASE_URL`. Ela nunca toca nos seus dados de exemplo. Mesmo assim, não execute testes com o endereço de um banco que outras pessoas usam.

## Atividade guiada

1. Acrescente estes riscos à tabela, na ordem do que custariam à Marina. Para cada um, escolha o nível mais barato que o vê e procure em `tests/` o arquivo que faz isso hoje. Escreva "ninguém" quando não houver.

- Uma regra aceita o que deveria recusar.
- Uma migração perde ou altera linhas antigas.
- Um programa que usa a API para de funcionar depois de uma mudança.
- Uma operação fica aberta, ou um papel pode fazer demais.
- Uma lista repete ou perde linhas.

2. Escreva uma seção "What it does not test" com três itens, cada um com o motivo.

Compare com a [resposta](../answers/README.pt-BR.md#um-plano-de-testes-por-risco). Para a ideia em geral, veja [uma estratégia de testes por risco](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m08/risk-based-strategy/README.pt-BR.md).

## Resumo

Liste os riscos pelo custo, dê a cada um o teste mais barato que consegue vê-lo e escreva o que fica de fora. Os lugares vazios da tabela são o trabalho deste módulo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Testar as regras](../testing-the-rules/README.pt-BR.md)
