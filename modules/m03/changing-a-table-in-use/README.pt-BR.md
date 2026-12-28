# Mudar uma tabela em uso

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Mudar uma tabela em passos que a versão antiga e a nova do serviço aceitam

## Pré-requisitos

[Índices com evidência](../indexes-with-evidence/README.pt-BR.md), com a migração 0002 aplicada no primeiro terminal.

## Conceitos

Imagine que a Lumen queira que a coluna `products.name` se chame `label`. Um `RENAME` leva um instante. Mas o banco e o serviço não mudam no mesmo instante: por alguns segundos ou horas, a versão antiga trabalha com a tabela nova. Se a versão nova falhar e você voltar atrás, acontece de novo.

A saída é ter as duas colunas por um tempo, com uma versão no meio:

- **Versão A** é a atual. Conhece só `name`.
- **Versão B** escreve nas duas colunas. Lê `label` e usa `name` quando `label` está vazia.
- **Versão C** conhece só `label`.

A tabela muda em três passos, cada um em uma migração:

1. **Expandir:** acrescente `label`, que pode ficar vazia. A versão A não percebe. Depois inicie a B no lugar da A.
2. **Mover:** quando não houver nenhuma A no ar, copie `name` para `label` onde falta, torne `label` obrigatória e `name` opcional. Depois inicie a C no lugar da B.
3. **Contrair:** quando não houver nenhuma B no ar, remova `name`.

A cada momento, duas versões vizinhas funcionam, então sempre dá para voltar uma. O custo é real: três migrações e uma versão a mais por causa de um nome. Se o serviço pode parar por um minuto, como o da Marina pode, renomear com o serviço parado é uma escolha honesta.

## Exemplos

O Stockhouse continua com `name`, então faça isto em uma cópia. A partir de `my-stockhouse`, crie a cópia ao lado. Isto funciona no Bash e no PowerShell:

```bash
cp -r ../my-stockhouse ../my-stockhouse-next
```

Na cópia, a versão B recebe mais uma linha em `Product`, abaixo de `name`:

```python
    label: Mapped[str | None] = mapped_column(String(200))
```

E uma migração, `migrations/versions/0003_product_label.py`:

```python
"""expand: products get a label beside the name"""
import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("products", sa.Column("label", sa.String(200), nullable=True))


def downgrade() -> None:
    op.drop_column("products", "label")
```

No terminal do lab, ainda em `my-stockhouse`, prepare as tabelas, tente o jeito direto e desfaça. O comando longo faz a mesma pergunta que `/ready`:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"
python -m alembic upgrade head
python -m app.seed
python tools/sql.py "ALTER TABLE products RENAME COLUMN name TO label"
python -c "from app.database import build_engine, database_state; from app.settings import load_settings; print(database_state(build_engine(load_settings().database_url)))"
python tools/sql.py "ALTER TABLE products RENAME COLUMN label TO name"
```

Agora expanda. Execute o comando longo nas duas pastas depois da migração e então acrescente um produto como a versão antiga faz:

```bash
cd ../my-stockhouse-next
python -m alembic upgrade head
# repeat the python -c command here, for version B
cd ../my-stockhouse
# repeat the python -c command here, for version A
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('PLUG-3', 'Plug, 3 pins')"
python tools/sql.py "SELECT sku, name, label FROM products ORDER BY sku"
```

## Resultados esperados

Depois de renomear direto, a versão A responde `database not migrated`: o serviço deixaria de estar pronto. Depois do passo de expandir, as duas pastas respondem `ready`, e a versão antiga ainda consegue escrever:

```text
sku       name              label
CABLE-10  Cable, 10 metres
LAMP-E27  LED lamp E27
PLUG-3    Plug, 3 pins
SWITCH-1  Single switch
(4 rows)
```

`PLUG-3` mostra por que a cópia dos dados espera a A sair: enquanto a A está no ar, chegam linhas novas sem `label`. Isto foi executado no Linux com PostgreSQL 17 em Docker.

## Erros comuns

Colocar os três passos em uma migração só: volta a ser um rename, só que mais longo. "Can't locate revision identified by '0003'": você executou o Alembic na pasta antiga, que não tem esse arquivo. Deixar o `--autogenerate` escrever a mudança: ele vê uma coluna que saiu e outra que chegou, não um nome novo, e os dados se perderiam.

## Segurança

Quase todo `ALTER TABLE` precisa da tabela só para si por um momento. Se uma consulta longa está usando a tabela, a mudança espera, e quem chega depois espera atrás dela. `SET lock_timeout = '2s'` antes da mudança faz com que ela desista, e você tenta de novo mais tarde. Remover a coluna é o passo que o `downgrade` não desfaz: ele consegue criar `name` de novo, mas vazia.

## Atividade guiada

1. Complete a tabela por previsão: cada versão consegue inserir um produto depois de cada passo?

| Depois de | A insere | B insere | C insere |
|---|---|---|---|
| Expandir | | | |
| Mover | | | |
| Contrair | | | |

2. Escreva o SQL dos passos de mover e contrair e execute no lab. Depois de cada um dos três passos, faça o papel de cada versão com estes comandos e corrija a sua tabela:

```bash
python tools/sql.py "INSERT INTO products (sku, name) VALUES ('A-1', 'x'); ROLLBACK"
python tools/sql.py "INSERT INTO products (sku, name, label) VALUES ('B-1', 'x', 'x'); ROLLBACK"
python tools/sql.py "INSERT INTO products (sku, label) VALUES ('C-1', 'x'); ROLLBACK"
```

3. Depois do passo de mover, execute o comando longo em `my-stockhouse`. A resposta dele concorda com a sua tabela? O que isso diz sobre `/ready`?
4. Limpe e feche o marco. Apague a pasta `my-stockhouse-next` e o arquivo `many-movements.sql` e confira o seu projeto no primeiro terminal, com o serviço no ar:

```bash
python tools/sql.py "DROP SCHEMA lab CASCADE"
python -m pytest -q
python ../backend-capstone-study-guide/practice/check.py 0.2
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.2/migrations migrations
```

Compare com a [resposta](../answers/README.pt-BR.md#mudar-uma-tabela-em-uso). Para outro exemplo, veja [evolução dos dados](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m05/data-evolution/README.pt-BR.md).

## Resumo

Expandir, mover, contrair. Cada passo aceita a versão que sai e a que chega, e nada é removido enquanto alguém ainda usa. O seu Stockhouse está agora no marco 0.2.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Índices com evidência](../indexes-with-evidence/README.pt-BR.md)
