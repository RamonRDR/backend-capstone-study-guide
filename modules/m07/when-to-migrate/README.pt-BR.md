# Quando migrar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Executar as migrações uma vez, antes da versão nova, mesmo quando várias cópias iniciam juntas

## Pré-requisitos

[Configuração por ambiente](../configuration-per-environment/README.pt-BR.md), com tudo em commits, o banco no ar e as duas variáveis definidas no terminal. O experimento e o teste só precisam de Python. No item 2 da atividade há um caminho sem o Docker.

## Conceitos

O M03 decidiu **como** mudar uma tabela em uso. Agora decida **quem** executa a migração e em que momento. Há três respostas comuns:

| Quem | Bom | Ruim |
|---|---|---|
| Uma pessoa, à mão | Simples | Um dia é esquecida |
| O serviço, quando inicia | Nunca é esquecida | Cada cópia tenta, e o serviço precisa de permissão para mudar tabelas a vida toda |
| Um passo da entrega, antes do serviço | Executa uma vez, e uma falha para a entrega | Mais um passo para manter |

O Stockhouse usa a terceira: é o serviço `migrate` do `compose.yaml`. Mas "uma vez" é um desejo. Duas pessoas podem entregar ao mesmo tempo, ou duas máquinas podem iniciar juntas. O Alembic lê a versão atual, decide o que falta e executa. Se duas cópias leem antes que uma escreva, as duas decidem o mesmo. São de novo os dois vendedores da Marina, com tabelas no lugar de lâmpadas.

A cura também é a mesma, um bloqueio. Ainda não há linha para bloquear, então o PostgreSQL oferece um [advisory lock](https://www.postgresql.org/docs/17/explicit-locking.html): um bloqueio sobre um número que você escolhe. Ele é liberado no fim da transação. O PostgreSQL não obriga ninguém a pedi-lo, então ele só protege quem usa `migrations/env.py`.

## Exemplos

Veja o problema primeiro. Salve isto como `together.py`. Ele trabalha em um esquema `lab`, que cria e apaga:

```python
"""Four copies of a new version start together, in an empty schema. How many can migrate?"""
import os
import subprocess
import sys

import psycopg

from app.settings import load_settings

url = load_settings().database_url
migrate = [sys.executable, "-m", "alembic", "upgrade", "head"]
environment = dict(os.environ, STOCKHOUSE_DATABASE_URL=url + "?options=-csearch_path%3Dlab")
reasons = set()
with psycopg.connect(url.replace("+psycopg", ""), autocommit=True) as connection:
    for attempt in range(1, 6):
        connection.execute("DROP SCHEMA IF EXISTS lab CASCADE")
        connection.execute("CREATE SCHEMA lab")
        copies = [subprocess.Popen(migrate, env=environment, stderr=subprocess.PIPE, text=True) for _ in range(4)]
        errors = [copy.communicate()[1] for copy in copies]
        print("attempt", attempt, "worked:", sum(copy.returncode == 0 for copy in copies), "of 4")
        reasons.update(line for error in errors for line in error.splitlines() if line.startswith("psycopg.errors"))
    connection.execute("DROP SCHEMA lab CASCADE")
print("\n".join(sorted(reasons)))
```

Execute com `python together.py`. Depois, em `migrations/env.py`, escreva o bloqueio entre `begin_transaction` e `run_migrations` e execute de novo:

```python
            with context.begin_transaction():
                # One at a time in each schema: whoever comes second waits here, and then finds nothing left to do.
                context.execute("SELECT pg_advisory_xact_lock(hashtext('stockhouse ' || current_schema()))")
                context.run_migrations()
```

## Resultados esperados

Antes e depois, no Linux com PostgreSQL 17 em Docker. Os primeiros números mudam a cada execução:

```text
attempt 1 worked: 3 of 4
attempt 2 worked: 1 of 4
attempt 3 worked: 2 of 4
attempt 4 worked: 2 of 4
attempt 5 worked: 1 of 4
psycopg.errors.UniqueViolation: duplicate key value violates unique constraint "pg_type_typname_nsp_index"

attempt 1 worked: 4 of 4
attempt 2 worked: 4 of 4
attempt 3 worked: 4 of 4
attempt 4 worked: 4 of 4
attempt 5 worked: 4 of 4
```

Sem o bloqueio, nada foi danificado aqui: o PostgreSQL recusou a segunda tabela com o mesmo nome. Mas uma cópia que falhou é uma entrega que para, com uma mensagem que ninguém entende. Uma migração que muda linhas talvez não fosse recusada.

## Erros comuns

Pedir o bloqueio depois de `run_migrations` ou em outra transação: não protege nada. Confiar no bloqueio para SQL digitado à mão. Migrar em `create_app`: com quatro processos, quatro migrações. Ler "nada falhou hoje" como prova: com duas cópias, o problema só é mais raro.

## Segurança

`together.py` apaga o esquema `lab` do banco do seu endereço. Use só com o banco de prática. Na loja, faça a cópia dos dados **antes** da migração: nenhum bloqueio traz uma linha de volta.

## Atividade guiada

1. Apague `together.py`, cujo resultado depende da sorte. Copie o teste que não depende e execute-o. Depois remova a linha do bloqueio, preveja a mensagem e quanto tempo o teste espera, execute e coloque a linha de volta:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/tests/test_migrations.py tests/
python -m pytest -q tests/test_migrations.py
```

2. Faça o commit. Agora uma migração que os dados reais recusam. Crie `migrations/versions/0005_lab.py`:

```python
"""lab: short names only"""
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(op.f("products_short_name"), "products", "char_length(name) <= 12")


def downgrade() -> None:
    op.drop_constraint(op.f("products_short_name"), "products", type_="check")
```

Com o serviço do `compose.yaml` no ar, entregue de dois jeitos e, depois de cada um, pergunte `curl http://127.0.0.1:8000/ready`. O jeito A constrói e migra primeiro. O jeito B é o comando de sempre. Em qual deles a Marina ainda consegue vender?

```bash
# Way A
docker compose build
docker compose run --rm migrate
# Way B
docker compose up --build --detach --wait
```

Sem o Docker, o jeito A é `python -m alembic upgrade head` em um terminal enquanto o `uvicorn` roda em outro. O jeito B é parar o `uvicorn`, migrar e só iniciá-lo se a migração der certo.

3. Apague o arquivo e inicie o serviço de novo. Depois escreva a decisão 0008: quem migra, as opções que você recusou e qual ordem usaria na loja. O que precisa ser verdade sobre as tabelas novas para o jeito A ser possível?

Compare com a [resposta](../answers/README.pt-BR.md#quando-migrar).

## Resumo

Migre em um passo da entrega, antes da versão nova, e pare a entrega quando ele falhar. Um bloqueio transforma "uma vez" de desejo em fato, para todos que usam a mesma porta.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Configuração por ambiente](../configuration-per-environment/README.pt-BR.md) · [Próxima: O pipeline do projeto](../the-project-pipeline/README.pt-BR.md)
