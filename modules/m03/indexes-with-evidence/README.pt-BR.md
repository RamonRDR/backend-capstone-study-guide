# Índices com evidência

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Criar um índice só depois de um plano medido e dizer quanto ele custa

## Pré-requisitos

[Consultas para perguntas reais](../queries-for-real-questions/README.pt-BR.md).

## Conceitos

Para achar as movimentações de um produto, o PostgreSQL lê a tabela inteira e joga fora o resto. Um índice é uma segunda cópia, ordenada, de algumas colunas, que diz onde cada linha está. Ele evita essa leitura e não é de graça: ocupa espaço, e cada movimentação nova também precisa ser escrita nele.

Então um índice é uma compra, e uma compra precisa de motivo. Pergunte três coisas: que pergunta do serviço está lenta, o que o plano diz antes e depois, e quanto pagamos. O histórico de um produto é um bom candidato, porque `GET /products/{sku}/movements` está no contrato e `movements` só cresce.

Sete linhas não provam nada. Você precisa de muitas linhas inventadas, no lab. `EXPLAIN (ANALYZE, BUFFERS)` executa a consulta e mostra o plano. Olhe primeiro para `Buffers`, o número de blocos de 8 kB que ela tocou, e para `Rows Removed by Filter`, o trabalho jogado fora. O tempo muda com a máquina e a cada execução, e os blocos quase não mudam.

## Exemplos

Salve isto como `many-movements.sql` em `my-stockhouse`. Ele serve só para a medição, então não faça commit dele:

```sql
-- Invented data for a measurement. Run it only in the schema lab.
INSERT INTO products (sku, name)
SELECT 'TEST-' || n, 'Test product ' || n FROM generate_series(1, 1000) AS n;

INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North'), ('SOUTH', 'South');

INSERT INTO movements (product_id, warehouse_id, change, reason, created_at)
SELECT 1 + n % 1000, 1 + n % 2, 1 + n % 9, 'purchase', '2026-01-01T00:00:00Z'::timestamptz + n * interval '1 minute'
FROM generate_series(1, 200000) AS n;

ANALYZE;
```

No terminal do lab, carregue em tabelas vazias e meça. O carregamento levou 7 segundos aqui:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"
python -m alembic upgrade head
python tools/sql.py many-movements.sql
python tools/sql.py "EXPLAIN (ANALYZE, BUFFERS) SELECT id, change, reason FROM movements WHERE product_id = 500 ORDER BY id"
python tools/sql.py "SELECT pg_size_pretty(pg_table_size('movements')) AS data, pg_size_pretty(pg_indexes_size('movements')) AS indexes"
```

A evidência está aí, então descreva o índice no modelo. Importe `Index` de `sqlalchemy` e acrescente esta linha a `__table_args__` de `Movement`. O `id` vem em segundo porque o histórico é lido nessa ordem:

```python
        Index("movements_by_product", "product_id", "id"),
```

Escreva a migração à mão, em `migrations/versions/0002_movements_by_product.py`:

```python
"""index for the history of a product"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("movements_by_product", "movements", ["product_id", "id"])


def downgrade() -> None:
    op.drop_index("movements_by_product", table_name="movements")
```

Execute `python -m alembic upgrade head` e `python -m alembic check` no lab e repita as duas medições. Para o custo de escrita, insira 100000 linhas com o índice e sem ele. O `ROLLBACK` no final desfaz as linhas e também o `DROP INDEX`:

```bash
python tools/sql.py "EXPLAIN (ANALYZE) INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT 1 + n % 1000, 1, 1, 'purchase' FROM generate_series(1, 100000) AS n; ROLLBACK"
python tools/sql.py "DROP INDEX movements_by_product; EXPLAIN (ANALYZE) INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT 1 + n % 1000, 1, 1, 'purchase' FROM generate_series(1, 100000) AS n; ROLLBACK"
```

## Resultados esperados

As linhas importantes do plano antes, encurtado:

```text
Gather Merge  (... rows=200 loops=1)
  Buffers: shared hit=1704
  ->  Sort
        ->  Parallel Seq Scan on movements
              Filter: (product_id = 500)
              Rows Removed by Filter: 99900
Execution Time: 10.036 ms
```

E depois:

```text
Sort  (... rows=200 loops=1)
  Buffers: shared hit=207
  ->  Bitmap Heap Scan on movements
        Heap Blocks: exact=200
        ->  Bitmap Index Scan on movements_by_product
              Index Cond: (product_id = 500)
Execution Time: 1.160 ms
```

| Medido aqui | Antes | Depois |
|---|---:|---:|
| Blocos tocados pela consulta | 1704 | 207 |
| Tamanho de todos os índices da tabela | 4408 kB | 8816 kB |
| Inserir 100000 linhas | 2,28 s | 2,55 s |

A consulta toca oito vezes menos blocos e paga com 4408 kB e cerca de 12% a mais de tempo em cada inserção. O serviço lê o histórico com frequência e registra uma movimentação por vez, então a compra vale a pena. Isto foi executado no Linux com PostgreSQL 17 em Docker. Os seus números serão outros, e a forma do plano também pode ser.

## Erros comuns

Medir uma vez só: a primeira execução pode ler do disco o que a segunda acha na memória, então repita. Um índice "por garantia" em cada coluna: toda movimentação paga por todos. Criar só no seu banco, à mão: a próxima máquina não o tem. Esquecer o `ANALYZE` depois de carregar muitas linhas: o planejador decide com estatísticas velhas.

## Segurança

`EXPLAIN ANALYZE` executa mesmo o comando. Com um `INSERT` ou um `DELETE`, a mudança acontece, a não ser que venha um `ROLLBACK` depois. `CREATE INDEX` também faz as escritas dessa tabela esperarem até ele terminar. Aqui isso é rápido. Em uma tabela grande em uso, o PostgreSQL tem `CREATE INDEX CONCURRENTLY`, que é mais lento e não pode ser executado dentro de uma transação.

## Atividade guiada

1. Uma pessoa da equipe quer um índice em `warehouse_id`, "porque filtramos por depósito". No lab, preveja se esta consulta vai usá-lo. Depois crie o índice `trial`, meça antes e depois, anote o tamanho e decida.

```bash
python tools/sql.py "EXPLAIN (ANALYZE, BUFFERS) SELECT warehouse_id, sum(change) FROM movements WHERE warehouse_id = 1 GROUP BY warehouse_id"
python tools/sql.py "CREATE INDEX trial ON movements (warehouse_id); ANALYZE movements"
python tools/sql.py "SELECT pg_size_pretty(pg_relation_size('trial')) AS size"
python tools/sql.py "DROP INDEX trial"
```

2. Outra pessoa pede um índice em `products.sku`, porque cada requisição procura um produto pelo `sku`. O que você responde e como prova?
3. No primeiro terminal, execute `python -m alembic upgrade head` e depois o `EXPLAIN` da aula com `product_id = 1`. O PostgreSQL usa o índice novo ali? Por quê?

Compare com a [resposta](../answers/README.pt-BR.md#índices-com-evidência). Para ler planos melhor, veja [planos de execução](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m09/execution-plans/README.pt-BR.md).

## Resumo

Diga qual é a pergunta, meça com muitas linhas, crie o índice em uma migração, meça de novo e escreva o preço. Um índice que nenhum plano usa é só custo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Consultas para perguntas reais](../queries-for-real-questions/README.pt-BR.md) · [Próxima: Mudar uma tabela em uso](../changing-a-table-in-use/README.pt-BR.md)
