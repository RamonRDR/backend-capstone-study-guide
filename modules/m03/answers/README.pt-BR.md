# M03: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Do domínio às tabelas

1. Nada no desenho. Uma linha entra em `warehouses`, e os saldos dele aparecem quando os produtos chegam.
2. Uma linha, em `products`. Com `sku` como chave, as 300 movimentações e os saldos guardam uma cópia do texto errado, e tudo precisa mudar junto. O domínio diz que um `sku` nunca muda, e essa continua sendo a regra para os clientes da API: aqui é a correção de um erro de digitação, não um nome novo.
3. Duas linhas para lâmpadas no Norte, uma com 25 e outra com 3. Cada vendedor pode ler uma diferente. Se você quiser o `id` mesmo assim, o par ainda precisa ser único, e aí o `id` não acrescenta nada.
4. Duas movimentações do mesmo produto no mesmo momento colidem, e uma venda correta é recusada. Isso acontece até com um usuário só: no PostgreSQL, `now()` devolve o início da transação, então uma transferência que registra duas movimentações dá a mesma hora às duas.

[Voltar para a aula](../from-domain-to-tables/README.pt-BR.md)

## Regras no banco

1. Os dois primeiros são recusados, e os dois últimos são aceitos:

```text
error: new row for relation "movements" violates check constraint "movements_change_something"
error: new row for relation "movements" violates check constraint "movements_known_reason"
INSERT 0 1
INSERT 0 1
```

2. O nome vazio passa porque, para o PostgreSQL, um texto vazio é um valor, e não `NULL`. Um `CHECK` poderia recusar, mas um nome ruim não estraga a contagem, então a verificação da requisição cuida disso, com uma mensagem clara. O marco deixa essa regra fora do banco.

A compra de menos cinco contradiz o domínio, em que uma compra é uma entrada. Antes de criar um `CHECK` que liga o sinal ao motivo, pergunte à Marina o que acontece quando um cliente devolve um produto ou quando uma compra volta para o fornecedor. Se você adivinhar agora, talvez precise mudar a tabela depois. O marco deixa essa regra para o código que registra movimentações. Outra decisão também é boa, se você escreveu o motivo.

3. A quantidade disponível precisa do saldo e das reservas, então a regra é do código. `balances_never_negative` fica por baixo como última proteção. Uma transferência são duas mudanças: uma transação no código junta as duas, e nenhuma restrição deste desenho enxerga que falta um lado. O código do depósito é do banco e já está lá: `warehouses_code_unique`.

[Voltar para a aula](../rules-in-the-database/README.pt-BR.md)

## Saldo e histórico

1. A consulta devolve uma linha, com 26 e 20. O histórico está certo e bate com a prateleira, então só o saldo muda:

```sql
UPDATE balances SET quantity = 20 WHERE product_id = 1 AND warehouse_id = 1;
```

Uma movimentação nova aqui seria um erro: a venda já está registrada.

2. A consulta não devolve nenhuma linha, porque os dois registros dizem 20 e os dois estão errados. Só a contagem descobre isso. O conserto muda os dois juntos, e a consulta continua vazia:

```sql
INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -1, 'correction');
UPDATE balances SET quantity = quantity - 1 WHERE product_id = 1 AND warehouse_id = 1;
```

3. Nada muda: o saldo continua em 19, e ainda existem 6 movimentações. O segundo comando quebra uma regra, e a ferramenta executa os dois em uma transação só, então o PostgreSQL também desfaz o primeiro:

```text
error: new row for relation "balances" violates check constraint "balances_never_negative"
DETAIL:  Failing row contains (1, 1, -11).
```

É assim que se evita a situação do item 1, e o M04 constrói o serviço sobre isso.

[Voltar para a aula](../balance-and-history/README.pt-BR.md)

## A primeira migração

1. O Alembic acha a coluna, e `/ready` responderia 503 com `database not migrated`, porque o serviço pediria uma coluna que não existe:

```text
FAILED: New upgrade operations detected: [('add_column', None, 'products', Column('barcode', String(length=40), table=<products>, nullable=False))]
```

2. Ele diz `No new upgrade operations detected.`, e a proteção sumiu. Dá para ver pedindo a lista ao PostgreSQL, que tem três nomes no lugar de quatro, ou tentando quebrar a regra: um saldo de -5 entra.

```sql
SELECT conname FROM pg_constraint
WHERE contype = 'c' AND connamespace = 'lab'::regnamespace
ORDER BY conname;
```

```text
conname
movements_change_something
movements_known_reason
products_sku_format
(3 rows)
```

O Alembic tem uma opção que compara os nomes das restrições `CHECK`, mas nunca o que elas dizem. Um teste que tenta quebrar cada regra é mais forte, e a próxima aula traz um.

3. Um exemplo da página, encurtado: "Na 0.1, um banco vazio contava como pronto. Poderíamos comparar o número da migração, criar as tabelas no início ou perguntar pelas tabelas e colunas que usamos. Escolhemos a última. A primeira pararia uma versão antiga que ainda funciona, e a segunda esconde uma migração dentro do início, onde duas cópias poderiam executá-la juntas. Um tipo ou uma regra que mudou não é notado, então as migrações também precisam de testes." A página completa está em `stockhouse/0.2/docs/decisions`, em inglês.

Uma boa página tem o problema que deu origem a ela, pelo menos duas opções que alguém poderia mesmo escolher, o motivo e uma consequência que não é agradável.

[Voltar para a aula](../first-migration/README.pt-BR.md)

## Dados iniciais

1. Nada. Ele responde `0 movements added.`, o saldo continua em 20, e o nome continua `Lamp`. O carregamento preenche o que falta e respeita o que existe. Se um dia você precisar corrigir nomes a partir do arquivo, isso é outro comando, com outro nome, porque sobrescreve o trabalho de alguém.

2. Ele acrescenta 7 movimentações e não muda nenhum saldo. A consulta devolve duas linhas:

```text
product_id  warehouse_id  balance  history
1           1             20       45
2           1             65       130
(2 rows)
```

O lugar que falta é o das lâmpadas no Sul. O histórico dele tem 20 que entram e 20 que saem, o que dá 0, e duas vezes 0 ainda é 0. As movimentações estão duplicadas ali e a consulta não consegue ver, então o relatório do que foi vendido mostraria 20 lâmpadas a mais. Uma verificação que compara somas só acha os erros que mudam uma soma.

3. `test_a_second_seed_adds_nothing`, porque ele conta as movimentações em vez de somar:

```text
FAILED tests/test_database.py::test_a_second_seed_adds_nothing - assert 7 == 0
1 failed, 25 passed in 1.67s
```

[Voltar para a aula](../seed-data/README.pt-BR.md)

## Consultas para perguntas reais

1. À mão: o Norte comprou 40 lâmpadas e 100 cabos, o que dá 140, e o Sul comprou 20 lâmpadas. A consulta não precisa de saldo, só de movimentações:

```sql
SELECT w.code AS warehouse, sum(m.change) AS bought
FROM movements AS m
JOIN warehouses AS w ON w.id = m.warehouse_id
WHERE m.reason = 'purchase'
  AND m.created_at >= '2026-11-01T00:00:00Z' AND m.created_at < '2026-12-01T00:00:00Z'
GROUP BY w.code
ORDER BY w.code;
```

```text
warehouse  bought
NORTH      140
SOUTH      20
(2 rows)
```

Um depósito que não comprou nada não aparece. Se a Marina precisa vê-lo com 0, comece por `warehouses` com um `LEFT JOIN` e ponha as condições da movimentação no `ON`.

2. A consulta do marco continua mostrando só as 32 lâmpadas, porque 22:30 na loja é 01:30 de 1º de dezembro em UTC. Com as bordas da loja, os cabos aparecem:

```sql
  AND m.created_at >= '2026-11-01T00:00:00-03:00' AND m.created_at < '2026-12-01T00:00:00-03:00'
```

```text
sku       sold
LAMP-E27  32
CABLE-10  5
(2 rows)
```

Um `-03:00` fixo só está certo onde o relógio nunca muda. Onde existe horário de verão, use o nome do fuso, como `'2026-11-01'::timestamp AT TIME ZONE 'America/New_York'`, e o PostgreSQL acha a diferença de cada data.

3. Por exemplo: "Se alguém vende às dez e meia da noite de 30 de novembro, em que mês o relatório deve mostrar a venda? De que cidade é o relógio que devemos seguir?". Os dados guardados não mudam com a resposta, só as bordas do relatório. Até ela responder, o marco usa UTC, e o arquivo diz isso com o `Z`. Uma boa pergunta mostra um caso concreto, não usa palavra técnica e tem uma resposta que muda a consulta.

[Voltar para a aula](../queries-for-real-questions/README.pt-BR.md)

## Índices com evidência

1. O plano não mudou. É um `Parallel Seq Scan` antes e depois, com o mesmo número de blocos:

```text
->  Parallel Seq Scan on movements
      Filter: (warehouse_id = 1)
size
1368 kB
(1 rows)
```

Com dois depósitos, metade da tabela atende à condição, e ler tudo em ordem é mais barato que saltar por um índice. A decisão é não: ele custaria 1368 kB e um pouco de tempo em cada inserção, sem dar nada em troca. Escreva também quando olhar de novo: com muitos depósitos ou com uma consulta que pede um depósito e um período curto.

2. Ele já existe. O PostgreSQL cria um índice para cada `UNIQUE`, porque precisa dele para achar valores repetidos. O plano no lab prova:

```bash
python tools/sql.py "EXPLAIN SELECT name FROM products WHERE sku = 'TEST-500'"
```

```text
Index Scan using products_sku_unique on products  (cost=0.28..8.29 rows=1 width=16)
```

3. Não. A tabela tem 7 linhas em um bloco só, e ler esse bloco é mais barato que ler antes o índice:

```text
Sort  (cost=1.15..1.16 rows=5 width=15)
  Sort Key: id
  ->  Seq Scan on movements  (cost=0.00..1.09 rows=5 width=15)
        Filter: (product_id = 1)
```

O índice existe, e o PostgreSQL escolhe a cada consulta. Por isso a evidência veio do lab e não dos dados iniciais.

[Voltar para a aula](../indexes-with-evidence/README.pt-BR.md)

## Mudar uma tabela em uso

1. A tabela como foi medida:

| Depois de | A insere | B insere | C insere |
|---|---|---|---|
| Expandir | Sim | Sim | Não: `name` ainda é obrigatória |
| Mover | Não: `label` agora é obrigatória | Sim | Sim |
| Contrair | Não | Não: `name` não existe mais | Sim |

Leia como uma escada: A e B, depois B e C, depois C. A versão B é a ponte, e nenhum passo aceita A e C juntas.

2. O passo de mover, em uma transação, e o passo de contrair:

```sql
-- Move
UPDATE products SET label = name WHERE label IS NULL;
ALTER TABLE products ALTER COLUMN label SET NOT NULL;
ALTER TABLE products ALTER COLUMN name DROP NOT NULL;

-- Contract
ALTER TABLE products DROP COLUMN name;
```

Se você esqueceu o `DROP NOT NULL`, a versão C falha até o passo de contrair, e não dá para ter B e C lado a lado. Se uma linha chegou depois do `UPDATE`, o PostgreSQL recusa a segunda linha com `column "label" of relation "products" contains null values`. Essa recusa é útil: ainda existe alguma A no ar.

3. Não. Ele responde `ready`, porque a coluna `name` ainda está lá, mas toda inserção da A falha. `/ready` prova que as colunas podem ser lidas, não que a versão consegue escrever. Quem protege você é a ordem dos passos, e `/ready` é só uma segunda verificação. Testar uma migração com dados é assunto do M06.

4. Todos os testes passam, o verificador não acha nada errado, e o último comando não mostra diferença, fora as pastas `__pycache__`:

```text
DROP SCHEMA
32 passed in 2.38s
Milestone 0.2, database running: 0 problem(s).
```

A mesma comparação com `app`, `queries`, `tools` e `tests` mostra só o que você mudou de propósito, como os espaços em volta do endereço, do M00. Se a comparação citar uma migração `0003`, você a escreveu na pasta errada: apague dali.

[Voltar para a aula](../changing-a-table-in-use/README.pt-BR.md)
