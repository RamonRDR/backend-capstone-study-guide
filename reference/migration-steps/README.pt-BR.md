# Passos de migração

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Como mudar as tabelas com o Alembic sem perder dados. Todo comando roda na pasta do projeto.

## alembic revision --autogenerate

Compara os modelos com o banco e escreve um rascunho da migração.

**Sintaxe**

```bash
python -m alembic revision --autogenerate --rev-id NUMBER -m "WHAT CHANGES"
```

**Exemplo**

```python
# python -m alembic revision --autogenerate --rev-id 0005 -m "note of a reservation"
def upgrade() -> None:
    op.add_column('reservations', sa.Column('note', sa.String(length=80), nullable=True))
```

**Cuidado:** Leia o rascunho antes de executar. Uma coluna renomeada aparece como uma removida e outra acrescentada, o que apagaria os dados.

**Aprenda:** [A primeira migração](../../modules/m03/first-migration/README.pt-BR.md) · [Documentação](https://alembic.sqlalchemy.org/en/latest/autogenerate.html#what-does-autogenerate-detect-and-what-does-it-not-detect)

## alembic upgrade head

Executa, em ordem, toda migração que o banco ainda não tem. Execute uma vez, antes de a nova versão começar.

**Sintaxe**

```bash
python -m alembic upgrade head
```

**Exemplo**

```text
python -m alembic upgrade head
python -m alembic current
0004 (head)
```

**Cuidado:** Enquanto ele roda, a versão antiga pode continuar no ar. As tabelas novas também precisam servir ao código antigo.

**Aprenda:** [Quando migrar](../../modules/m07/when-to-migrate/README.pt-BR.md) · [Documentação](https://alembic.sqlalchemy.org/en/latest/tutorial.html#running-our-first-migration)

## alembic check

Falha quando os modelos descrevem algo que nenhuma migração cria. O pipeline o executa depois de `upgrade head`.

**Sintaxe**

```bash
python -m alembic check
```

**Exemplo**

```text
No new upgrade operations detected.

(with a new column in the models, shortened)
FAILED: New upgrade operations detected: [('add_column', None, 'reservations', Column('note', ...))]
```

**Cuidado:** Ele não vê tudo. Uma condição alterada em um `CHECK` passa, então teste a regra também com uma linha errada.

**Aprenda:** [Testar migrações](../../modules/m06/testing-migrations/README.pt-BR.md) · [Documentação](https://alembic.sqlalchemy.org/en/latest/autogenerate.html#running-alembic-check-to-test-for-new-upgrade-operations)

## alembic current

Diz em qual migração o banco está. `history` lista todas, da mais nova para a mais antiga.

**Sintaxe**

```bash
python -m alembic current
python -m alembic history
```

**Exemplo**

```text
0004 (head)

0003 -> 0004 (head), users, tokens and who did each change
0002 -> 0003, transfers, reservations and repeated requests
0001 -> 0002, index for the history of a product
<base> -> 0001, first tables
```

**Cuidado:** Uma resposta vazia indica um banco sem migrações ou o endereço de outro banco. Confira `STOCKHOUSE_DATABASE_URL`.

**Aprenda:** [A primeira migração](../../modules/m03/first-migration/README.pt-BR.md) · [Documentação](https://alembic.sqlalchemy.org/en/latest/tutorial.html#getting-information)

## alembic downgrade

Desfaz migrações até a que você indicar. Use na prática e nos testes. Na loja, prefira a imagem anterior ou uma nova correção.

**Sintaxe**

```bash
python -m alembic downgrade REVISION
```

**Exemplo**

```text
python -m alembic downgrade 0002
(with a transfer already recorded, shortened)
sqlalchemy.exc.IntegrityError: (psycopg.errors.CheckViolation) check constraint "movements_known_reason"
of relation "movements" is violated by some row
```

**Cuidado:** Voltar apaga as colunas e tabelas que a migração criou, com os dados delas. Aqui o comando para e desfaz tudo, porque a regra antiga não tem lugar para uma transferência.

**Aprenda:** [Voltar uma versão](../../modules/m07/going-back/README.pt-BR.md) · [Documentação](https://alembic.sqlalchemy.org/en/latest/tutorial.html#downgrading)

## alembic --sql

Mostra o SQL de uma migração sem conectar ao banco, para que alguém possa ler antes de executar.

**Sintaxe**

```bash
python -m alembic upgrade FROM:TO --sql
python -m alembic downgrade FROM:TO --sql
```

**Exemplo**

```sql
-- python -m alembic downgrade 0002:0001 --sql, shortened
DROP INDEX movements_by_product;

UPDATE alembic_version SET version_num='0001' WHERE alembic_version.version_num = '0002';
```

**Cuidado:** Ele não sabe em que migração o seu banco está. Sem um começo, um `upgrade` mostra tudo desde a primeira migração.

**Aprenda:** [Mudar uma tabela em uso](../../modules/m03/changing-a-table-in-use/README.pt-BR.md) · [Documentação](https://alembic.sqlalchemy.org/en/latest/offline.html)

## Expand, copy, contract

Renomeia ou substitui uma coluna enquanto duas versões do serviço usam a tabela. Cada passo aceita a versão anterior.

**Sintaxe**

```text
1. Expand:   add the new column, empty
2. Deploy the version that writes both columns
3. Copy:     fill the old rows, when the first version is gone
4. Deploy the version that uses only the new column
5. Contract: remove the old column, in a later version
```

**Exemplo**

```python
# products.name becomes products.label, first step
op.add_column("products", sa.Column("label", sa.String(200), nullable=True))
```

**Cuidado:** O último passo fecha o caminho de volta. Faça só quando ninguém mais usar uma versão que precisa da coluna antiga.

**Aprenda:** [Mudar uma tabela em uso](../../modules/m03/changing-a-table-in-use/README.pt-BR.md) · [Documentação](https://alembic.sqlalchemy.org/en/latest/ops.html#alembic.operations.Operations.add_column)

## Named constraint

Dá a cada regra de uma tabela um nome que uma migração futura consegue remover e que uma mensagem de erro mostra.

**Sintaxe**

```python
op.create_check_constraint(op.f("TABLE_NAME"), "TABLE", "CONDITION")
```

**Exemplo**

```python
# migrations/versions/0003_transfers_and_reservations.py
REASONS = "movements_known_reason"
op.drop_constraint(op.f(REASONS), "movements", type_="check")
op.create_check_constraint(op.f(REASONS), "movements", "reason IN ('purchase', 'sale', 'correction', 'transfer')")
```

**Cuidado:** Sem `op.f`, a convenção de nomes pode acrescentar o nome da tabela outra vez, e a restrição não é encontrada.

**Aprenda:** [Regras no banco](../../modules/m03/rules-in-the-database/README.pt-BR.md) · [Documentação](https://alembic.sqlalchemy.org/en/latest/naming.html)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Padrões de banco de dados](../database-patterns/README.pt-BR.md) · [Próxima: Transações e concorrência](../transactions-and-concurrency/README.pt-BR.md)
