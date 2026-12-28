# Saldo e histórico

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Manter um histórico que explica o saldo e provar que os dois concordam

## Pré-requisitos

[Regras no banco](../rules-in-the-database/README.pt-BR.md), com o terminal do lab aberto e a decisão 0002, do M02, em `docs/decisions/`.

## Conceitos

No M02 você decidiu guardar o saldo e também o histórico. O preço dessa decisão era conhecido: dois lugares podem discordar. Nenhuma restrição impede isso, porque a regra envolve muitas linhas. O que você pode fazer é achar toda discordância com uma consulta e executá-la sempre que quiser.

A consulta tem dois detalhes fáceis de errar:

- `FULL JOIN` mantém as linhas dos dois lados. Um saldo sem nenhuma movimentação aparece, e um histórico sem saldo também.
- `IS DISTINCT FROM` compara mesmo quando um lado é `NULL`. Com `<>`, o resultado dessa comparação é desconhecido, e os piores casos somem da resposta.

Quando os dois discordam, não iguale os números e pronto. Primeiro conte a prateleira, porque é ela que diz que lado está errado. Se falta algo no histórico, acrescente uma movimentação com o motivo `correction`. Se o saldo está errado, volte o saldo para a soma do histórico. Nos dois casos, as movimentações antigas ficam como estão.

## Exemplos

Crie a pasta `queries` e, dentro dela, o arquivo `disagreements.sql`:

```sql
-- Does the history explain every balance? A correct database returns no line.
SELECT product_id, warehouse_id, b.quantity AS balance, h.total AS history
FROM balances AS b
FULL JOIN (
    SELECT product_id, warehouse_id, sum(change) AS total
    FROM movements
    GROUP BY product_id, warehouse_id
) AS h USING (product_id, warehouse_id)
WHERE b.quantity IS DISTINCT FROM h.total
ORDER BY product_id, warehouse_id;
```

No terminal do lab, tire as sobras da aula anterior e registre um histórico curto de lâmpadas no Norte, primeiro sem o saldo:

```bash
python tools/sql.py "DELETE FROM movements; DELETE FROM balances"
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 40, 'purchase'), (1, 1, -12, 'sale'), (1, 1, -3, 'correction')"
python tools/sql.py queries/disagreements.sql
python tools/sql.py "INSERT INTO balances (product_id, warehouse_id, quantity) VALUES (1, 1, 25)"
python tools/sql.py queries/disagreements.sql
```

Agora alguém acha mais uma lâmpada na prateleira e edita o saldo direto. Encontre a discordância e conserte com uma correção:

```bash
python tools/sql.py "UPDATE balances SET quantity = 26 WHERE product_id = 1 AND warehouse_id = 1"
python tools/sql.py queries/disagreements.sql
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, 1, 'correction')"
python tools/sql.py queries/disagreements.sql
```

## Resultados esperados

As quatro respostas da consulta, na ordem. Na primeira, o saldo ainda não existe:

```text
product_id  warehouse_id  balance  history
1           1                      25
(1 rows)

product_id  warehouse_id  balance  history
(0 rows)

product_id  warehouse_id  balance  history
1           1             26       25
(1 rows)

product_id  warehouse_id  balance  history
(0 rows)
```

A prateleira tem 26, e agora o histórico diz por quê. As três movimentações antigas não mudaram. Isto foi executado no Linux com PostgreSQL 17 em Docker.

## Erros comuns

Editar ou apagar uma movimentação antiga para a soma bater: o relatório do mês passado muda em silêncio. Consertar o saldo de forma automática toda noite: os números parecem certos, e o defeito que os estraga continua vivo. Ler uma resposta vazia como "o estoque está certo": ela só diz que os dois registros concordam.

## Segurança

`DELETE` sem `WHERE` esvazia a tabela. Aqui ele é executado no `lab`, com linhas inventadas. Confira em que terminal você está antes de cada comando que apaga: `python tools/sql.py "SHOW search_path"` responde `lab` no terminal certo.

## Atividade guiada

Continue no lab, onde os dois lados dizem 26. Para cada situação, nesta ordem, preveja a resposta de `disagreements.sql` e depois escreva e execute o conserto:

1. Um script registrou uma venda de 6 lâmpadas em `movements` e parou antes de mudar o saldo. A prateleira tem 20. Insira a movimentação de -6 para criar a situação.
2. Depois desse conserto, alguém conta a prateleira e encontra 19: uma lâmpada quebrou, e ninguém registrou.
3. Envie uma venda de 30 com a movimentação e o saldo em um comando só, como abaixo. O que fica em cada tabela depois?

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -30, 'sale'); UPDATE balances SET quantity = quantity - 30 WHERE product_id = 1 AND warehouse_id = 1"
```

Compare com a [resposta](../answers/README.pt-BR.md#saldo-e-histórico).

## Resumo

O histórico explica o saldo, e uma consulta prova que os dois concordam. Conte primeiro, conserte o lado que está errado e nunca reescreva o passado.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Regras no banco](../rules-in-the-database/README.pt-BR.md) · [Próxima: A primeira migração](../first-migration/README.pt-BR.md)
