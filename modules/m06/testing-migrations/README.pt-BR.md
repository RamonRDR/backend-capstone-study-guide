# Testar migrações

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Testar uma migração com dados já nas tabelas, não só com o banco vazio

## Pré-requisitos

[Testar pedidos simultâneos](../testing-simultaneous-requests/README.pt-BR.md), com tudo em commits.

## Conceitos

Os seus testes executam todas as migrações muitas vezes, sempre em tabelas vazias. Na loja é o contrário: uma migração é executada uma vez, e as tabelas estão cheias. Os erros perigosos moram nessa diferença. Um `UPDATE` ou um `DELETE` em uma tabela vazia não faz nada, e uma coluna obrigatória nova entra sem reclamação. O histórico da Marina é a única cópia do que aconteceu, e nenhuma versão futura traz de volta uma linha perdida.

Então o teste faz o mesmo caminho que a loja:

1. Migra até uma versão **mais antiga** e para ali.
2. Escreve linhas com SQL puro. Os modelos descrevem hoje, e essas linhas são de ontem.
3. Migra até a versão mais nova e compara as linhas uma a uma.

Voltar pede o mesmo cuidado. O marco 0.2 não conhece o motivo `transfer`, então o `downgrade` da 0003 tem duas escolhas honestas: recusar ou apagar histórico. O nosso recusa, e uma recusa é um comportamento que também precisa de teste.

## Exemplos

Complete `tests/test_migrations.py`. Os imports e os dados ficam acima do teste que você já tem:

```python
import pytest
from alembic import command
from sqlalchemy import text

from app.database import build_engine

OLD_DATA = """
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'LED lamp E27');
INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North');
INSERT INTO balances VALUES (1, 1, 25);
INSERT INTO movements (product_id, warehouse_id, change, reason)
VALUES (1, 1, 40, 'purchase'), (1, 1, -12, 'sale'), (1, 1, -3, 'correction');
"""


@pytest.fixture
def scratch(empty_url):
    engine = build_engine(empty_url)
    yield engine
    engine.dispose()
```

E isto fica abaixo dele:

```python
@pytest.mark.parametrize("version", ["0002", "0003"])
def test_the_data_of_an_older_version_survives(alembic, scratch, version):
    command.upgrade(alembic, version)
    with scratch.begin() as connection:
        connection.execute(text(OLD_DATA))
    command.upgrade(alembic, "head")
    with scratch.connect() as connection:
        rows = connection.execute(text("SELECT id, change, reason FROM movements ORDER BY id")).all()
        assert rows == [(1, 40, "purchase"), (2, -12, "sale"), (3, -3, "correction")]
        assert connection.scalar(text("SELECT quantity FROM balances")) == 25
```

Execute e faça o commit. Depois copie o arquivo pronto, que acrescenta o caminho de volta, e execute também:

```bash
python -m pytest -q tests/test_migrations.py
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_migrations.py tests/
python -m pytest -q tests/test_migrations.py
```

## Resultados esperados

Os seus testes passam. O arquivo pronto também passa, e mesmo assim o comando termina com erro. Executado no Linux com PostgreSQL 17 em Docker e Python 3.13, encurtado:

```text
3 passed in 0.86s

6 passed in 1.22s
ResourceWarning: <psycopg.Connection object at 0x7f7f7ab5f6b0> was deleted while still open.
```

Na suíte inteira, o mesmo aviso fez falhar um teste inocente de `test_service.py`, porque o Python limpa a memória quando quer. Para você, o erro pode aparecer em outro lugar. A causa é um defeito real, e é nosso: `migrations/env.py` só fecha a conexão quando a migração funciona. Quando uma migração é recusada, a conexão fica aberta. Nenhum teste tinha feito uma migração falhar. Conserte a última parte de `migrations/env.py`:

```python
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=Base.metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()  # also when a migration fails, or its connection stays open
```

Agora os seis passam, e nada vem depois.

## Erros comuns

Carregar as linhas antigas com `app/seed.py`: ele escreve colunas de hoje, que não existem na 0002. Comparar só a quantidade de linhas: uma quantidade alterada mantém a contagem. Testar só a partir da versão anterior: uma loja que pulou uma versão passa por dois passos. Editar uma migração antiga para o teste passar: os bancos que já a executaram não mudam.

## Segurança

É tentador testar com uma cópia do banco real. Essa cópia tem o histórico real e pessoas reais, e acaba em um notebook. Escreva algumas linhas inventadas que tenham os mesmos formatos. E antes de uma migração com dados reais, um teste que passa não substitui um backup.

## Atividade guiada

Faça o commit do conserto. Depois plante cada erro, preveja quais dos seis testes falham, execute só `tests/test_migrations.py` e desfaça.

1. Uma limpeza que ninguém pediu. Na migração 0003, como primeira linha de `upgrade`. Por que só uma das duas versões percebe?

```python
    op.execute("DELETE FROM movements WHERE reason = 'correction'")
```

2. Um caminho de volta "prestativo". No mesmo arquivo, como primeira linha de `downgrade`. O que alguém diria para defendê-lo?

```python
    op.execute("DELETE FROM movements WHERE reason = 'transfer'")
```

3. Um arquivo novo, `migrations/versions/0005_lab.py`, com uma coluna obrigatória. Ele funciona em tabelas vazias:

```python
"""lab: a required column"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("products", sa.Column("unit", sa.String(20), nullable=False))


def downgrade() -> None:
    op.drop_column("products", "unit")
```

Apague o arquivo no final. Compare com a [resposta](../answers/README.pt-BR.md#testar-migrações).

## Resumo

Teste uma migração a partir de uma versão antiga com linhas dentro, compare as linhas e não a contagem, e teste a recusa do caminho de volta. Uma migração que falha também é um caminho do seu código.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Testar pedidos simultâneos](../testing-simultaneous-requests/README.pt-BR.md) · [Próxima: Avaliar a suíte](../judging-the-suite/README.pt-BR.md)
