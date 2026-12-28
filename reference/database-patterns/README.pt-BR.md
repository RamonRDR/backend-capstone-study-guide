# Padrões de banco de dados

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Regras e consultas no PostgreSQL que mantêm o estoque certo e respondem a perguntas reais.

## CHECK

Recusa uma linha que quebra uma regra simples, seja quem for que escreva: o serviço, um script ou uma pessoa.

**Sintaxe**

```sql
CONSTRAINT name CHECK (condition)
```

**Exemplo**

```text
CHECK (quantity >= 0)

UPDATE balances SET quantity = -1
error: new row for relation "balances" violates check constraint "balances_never_negative"
```

**Cuidado:** Um `CHECK` aceita `NULL`, então acrescente também `NOT NULL`. Ele também só vê uma linha: não consegue somar as reservas.

**Aprenda:** [Regras no banco](../../modules/m03/rules-in-the-database/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/ddl-constraints.html#DDL-CONSTRAINTS-CHECK-CONSTRAINTS)

## UNIQUE

Impede duas linhas com o mesmo valor, inclusive quando duas requisições chegam juntas.

**Sintaxe**

```sql
CONSTRAINT name UNIQUE (column)
```

**Exemplo**

```text
INSERT INTO warehouses (code, name) VALUES ('NORTH', 'x')
error: duplicate key value violates unique constraint "warehouses_code_unique"
DETAIL:  Key (code)=(NORTH) already exists.
```

**Cuidado:** Perguntar antes com um `SELECT` não o substitui. Duas requisições podem ler juntas "não existe".

**Aprenda:** [Do domínio às tabelas](../../modules/m03/from-domain-to-tables/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/ddl-constraints.html#DDL-CONSTRAINTS-UNIQUE-CONSTRAINTS)

## FOREIGN KEY

Faz uma linha apontar para outra que existe. Um saldo não pode pertencer a um produto desconhecido.

**Sintaxe**

```sql
CONSTRAINT name FOREIGN KEY (column) REFERENCES other_table (id)
```

**Exemplo**

```text
UPDATE balances SET product_id = 99 WHERE product_id = 1
error: insert or update on table "balances" violates foreign key constraint "balances_product_id_fk"
DETAIL:  Key (product_id)=(99) is not present in table "products".
```

**Cuidado:** O PostgreSQL não cria um índice na coluna que aponta. Crie um só quando uma pergunta real precisar dele.

**Aprenda:** [Regras no banco](../../modules/m03/rules-in-the-database/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/ddl-constraints.html#DDL-CONSTRAINTS-FK)

## GENERATED ALWAYS AS IDENTITY

Deixa o banco numerar as linhas e recusa um número escolhido à mão.

**Sintaxe**

```sql
id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY
```

**Exemplo**

```text
INSERT INTO products (id, sku, name) VALUES (9, 'X-1', 'x')
error: cannot insert a non-DEFAULT value into column "id"
DETAIL:  Column "id" is an identity column defined as GENERATED ALWAYS.
```

**Cuidado:** Os números têm buracos, porque uma inserção desfeita também gasta um. Nunca use esses números para contar linhas.

**Aprenda:** [Do domínio às tabelas](../../modules/m03/from-domain-to-tables/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/ddl-identity-columns.html)

## Period with two edges

Seleciona um mês sem perder a última noite: o começo entra, e o começo do mês seguinte não.

**Sintaxe**

```sql
WHERE moment >= 'START' AND moment < 'START OF THE NEXT PERIOD'
```

**Exemplo**

```sql
-- queries/what-was-sold.sql, shortened
WHERE m.reason = 'sale'
  AND m.created_at >= '2026-11-01T00:00:00Z' AND m.created_at < '2026-12-01T00:00:00Z'
```

**Cuidado:** O `Z` significa UTC, e o novembro da loja pode começar algumas horas antes ou depois. Pergunte qual relógio vale.

**Aprenda:** [Consultas para perguntas reais](../../modules/m03/queries-for-real-questions/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/datatype-datetime.html#DATATYPE-TIMEZONES)

## LEFT JOIN with coalesce

Mantém a linha de um produto ou depósito que ainda não tem nada e mostra 0 no lugar de um valor vazio.

**Sintaxe**

```sql
SELECT coalesce(b.column, 0) FROM a LEFT JOIN b ON b.a_id = a.id
```

**Exemplo**

```sql
-- queries/where-is-everything.sql
SELECT p.sku, w.code AS warehouse, coalesce(b.quantity, 0) AS quantity
FROM products AS p
CROSS JOIN warehouses AS w
LEFT JOIN balances AS b ON b.product_id = p.id AND b.warehouse_id = w.id
ORDER BY p.sku, w.code;
```

**Cuidado:** Uma condição sobre a tabela da direita fica no `ON`. No `WHERE`, ela remove as linhas vazias que você queria manter.

**Aprenda:** [Consultas para perguntas reais](../../modules/m03/queries-for-real-questions/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/queries-table-expressions.html#QUERIES-JOIN)

## IS DISTINCT FROM

Compara dois valores mesmo quando um deles é `NULL`. A conferência entre saldo e histórico depende disso.

**Sintaxe**

```sql
WHERE a IS DISTINCT FROM b
```

**Exemplo**

```text
-- the end of queries/disagreements.sql: WHERE b.quantity IS DISTINCT FROM h.total
python tools/sql.py queries/disagreements.sql
product_id  warehouse_id  balance  history
(0 rows)
```

**Cuidado:** Com `<>`, um saldo sem histórico dá `NULL`, e o pior caso some do resultado.

**Aprenda:** [Saldo e histórico](../../modules/m03/balance-and-history/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/functions-comparison.html)

## sum() OVER

Soma as linhas até cada uma delas, para que o histórico mostre o saldo depois de cada movimentação.

**Sintaxe**

```sql
sum(column) OVER (ORDER BY id)
```

**Exemplo**

```text
-- queries/what-happened.sql
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
```

**Cuidado:** Ordene por algo único, como `id`. Linhas com o mesmo momento mostrariam todas o mesmo total.

**Aprenda:** [Consultas para perguntas reais](../../modules/m03/queries-for-real-questions/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/tutorial-window.html)

## Index for one question

Faz uma consulta frequente ler poucas linhas. Ponha primeiro a coluna comparada com `=` e depois a que dá a ordem.

**Sintaxe**

```sql
CREATE INDEX name ON table_name (filter_column, order_column)
```

**Exemplo**

```python
# migrations/versions/0002_movements_by_product.py: the history of one product, the newest first
op.create_index("movements_by_product", "movements", ["product_id", "id"])
```

**Cuidado:** Todo índice deixa cada inserção um pouco mais lenta. Um índice que nenhum plano usa é só custo.

**Aprenda:** [Índices com evidência](../../modules/m03/indexes-with-evidence/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/indexes-multicolumn.html)

## EXPLAIN (ANALYZE, BUFFERS)

Executa uma consulta e mostra o plano, o tempo e os blocos lidos. É a evidência a favor ou contra um índice.

**Sintaxe**

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT ...
```

**Exemplo**

```text
EXPLAIN (ANALYZE, BUFFERS) SELECT id FROM movements WHERE product_id = 1 ORDER BY id DESC LIMIT 51
(shortened, with 12 movements in the table)
->  Bitmap Index Scan on movements_by_product (actual time=0.233..0.233 rows=8 loops=1)
      Index Cond: (product_id = 1)
Execution Time: 0.327 ms
```

**Cuidado:** `ANALYZE` executa de verdade um `UPDATE` ou um `DELETE`. E um plano com dez linhas não diz nada sobre uma tabela grande: meça com muitas linhas inventadas.

**Aprenda:** [Índices com evidência](../../modules/m03/indexes-with-evidence/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/using-explain.html#USING-EXPLAIN-ANALYZE)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Erros e status codes](../errors-and-status-codes/README.pt-BR.md) · [Próxima: Passos de migração](../migration-steps/README.pt-BR.md)
