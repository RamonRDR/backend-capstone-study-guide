# Consultas para perguntas reais

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Responder às perguntas do cliente com uma consulta cada e conferir o resultado à mão

## Pré-requisitos

[Dados iniciais](../seed-data/README.pt-BR.md), com os dados iniciais carregados no primeiro terminal e o `continue` de volta no lugar.

## Conceitos

A Marina não pede tabelas. Ela pergunta "onde está tudo?", "por que o Norte tem 25 lâmpadas?" e "o que vendemos em novembro?". Cada pergunta vira uma consulta em um arquivo, com o nome da pergunta. Se uma pergunta precisa de três consultas e uma planilha, o desenho das tabelas deve estar errado, e agora é o momento barato de descobrir.

Uma consulta que executa não é uma consulta certa. Antes de escrever, conte a resposta à mão com as sete movimentações de `app/seed.py`. Assim a consulta tem com o que ser comparada. Inclua o que é fácil perder: um produto que nunca entrou, um saldo que chegou a zero.

Os meses escondem uma armadilha. `timestamptz` guarda um momento, não uma data de calendário de parede. A última noite de novembro na loja pode já ser dezembro em UTC. Então um mês é um início e um fim, e os dois precisam de fuso horário. Escreva o fim como "antes de primeiro de dezembro". Assim nenhum último segundo se perde, e a consulta não depende de quantos dias o mês tem.

## Exemplos

Comece pelos testes, que guardam as respostas contadas à mão. Três deles falham, porque os arquivos não existem:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.2/tests/test_queries.py tests/test_queries.py
python -m pytest -q tests/test_queries.py
```

Crie `queries/where-is-everything.sql`. Ele começa com todos os pares possíveis, para nada sumir:

```sql
-- How many units of each product are in each warehouse? A product with none still appears.
SELECT p.sku, w.code AS warehouse, coalesce(b.quantity, 0) AS quantity
FROM products AS p
CROSS JOIN warehouses AS w
LEFT JOIN balances AS b ON b.product_id = p.id AND b.warehouse_id = w.id
ORDER BY p.sku, w.code;
```

Depois `queries/what-happened.sql`, em que uma função de janela soma as mudanças até cada linha:

```sql
-- Why does North have this number of lamps? One line per movement, with the balance after it.
SELECT to_char(m.created_at AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS day, m.reason, m.change,
       sum(m.change) OVER (ORDER BY m.id) AS balance
FROM movements AS m
JOIN products AS p ON p.id = m.product_id
JOIN warehouses AS w ON w.id = m.warehouse_id
WHERE p.sku = 'LAMP-E27' AND w.code = 'NORTH'
ORDER BY m.id;
```

E `queries/what-was-sold.sql`, com as duas bordas do mês:

```sql
-- How many units of each product were sold in November 2026?
SELECT p.sku, -sum(m.change) AS sold
FROM movements AS m
JOIN products AS p ON p.id = m.product_id
WHERE m.reason = 'sale'
  AND m.created_at >= '2026-11-01T00:00:00Z' AND m.created_at < '2026-12-01T00:00:00Z'
GROUP BY p.sku
ORDER BY sold DESC, p.sku;
```

```bash
python tools/sql.py queries/where-is-everything.sql
python tools/sql.py queries/what-happened.sql
python tools/sql.py queries/what-was-sold.sql
python -m pytest -q
```

## Resultados esperados

Executado no Linux com PostgreSQL 17 em Docker:

```text
sku       warehouse  quantity
CABLE-10  NORTH      65
CABLE-10  SOUTH      0
LAMP-E27  NORTH      25
LAMP-E27  SOUTH      0
SWITCH-1  NORTH      0
SWITCH-1  SOUTH      0
(6 rows)
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
(3 rows)
sku       sold
LAMP-E27  32
(1 rows)
```

À mão: 12 lâmpadas saíram do Norte e 20 do Sul, o que dá 32. Os 35 cabos foram vendidos em 2 de dezembro, então ficam fora. Todos os testes passam: `32 passed` no total.

## Erros comuns

Juntar `products` com `balances` e também com `movements` e depois somar `quantity`: cada saldo se repete uma vez para cada movimentação, e as 25 lâmpadas viram 125. Usar `BETWEEN` com o último dia do mês: esse dia termina no primeiro segundo. Mudar o número esperado de um teste até ele passar: antes, conte de novo à mão.

## Segurança

Estes arquivos só leem. Se uma pergunta parece precisar de um `UPDATE`, ela não é uma pergunta. Os valores estão fixos nos arquivos porque ninguém de fora os preenche. Quando um valor vier de uma requisição, no M04, ele vai como parâmetro e nunca dentro do texto do SQL.

## Atividade guiada

1. A Marina pergunta: "quantas unidades cada depósito comprou em novembro?". Conte a resposta à mão com `app/seed.py` e anote. Depois escreva `bought.sql` fora de `queries`, execute e compare.
2. No terminal do lab, recomece o esquema, migre e carregue os dados iniciais. Depois registre uma venda de 5 cabos na última noite de novembro, em uma loja três horas atrás de UTC:

```bash
python tools/sql.py "INSERT INTO movements (product_id, warehouse_id, change, reason, created_at) SELECT product_id, warehouse_id, -5, 'sale', '2026-11-30T22:30:00-03:00' FROM balances WHERE quantity = 65; UPDATE balances SET quantity = 60 WHERE quantity = 65"
```

Preveja o que `what-was-sold.sql` diz agora e confira. Depois mude uma cópia da consulta para que novembro seja o novembro dessa loja.

3. Que novembro está certo? Escreva a pergunta que você enviaria à Marina, sem as palavras UTC e fuso horário.

Compare com a [resposta](../answers/README.pt-BR.md#consultas-para-perguntas-reais).

## Resumo

Uma pergunta, uma consulta, uma resposta contada à mão antes. Mantenha os zeros à vista e dê a cada mês um início, um fim e um fuso horário.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Dados iniciais](../seed-data/README.pt-BR.md) · [Próxima: Índices com evidência](../indexes-with-evidence/README.pt-BR.md)
