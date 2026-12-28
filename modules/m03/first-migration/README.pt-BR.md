# A primeira migração

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Criar o esquema do PostgreSQL com uma migração e conferi-lo com os modelos

## Pré-requisitos

[Saldo e histórico](../balance-and-history/README.pt-BR.md). Volte ao primeiro terminal, o que não tem `lab` no endereço.

## Conceitos

No lab você criou as tabelas com `create_all` e jogou tudo fora para acrescentar uma regra. Com dados reais, não dá para jogar fora. Uma migração é um arquivo pequeno que leva o banco de um estado ao seguinte e também diz como voltar. Os arquivos ficam em ordem no repositório, então todo banco consegue chegar ao mesmo estado.

O Alembic guarda o número da última migração aplicada em uma tabela própria, `alembic_version`, e usa três arquivos:

- `alembic.ini` diz onde estão as migrações. Não tem endereço nem senha.
- `migrations/env.py` faz a conexão, com a mesma variável do serviço, e mostra os modelos ao Alembic.
- `migrations/script.py.mako` é o formulário que cada migração nova preenche.

Agora `/ready` também precisa de um significado novo. Na 0.1 ele perguntava só se o PostgreSQL responde, e um banco sem tabelas também responde. Na 0.2 o serviço pergunta por cada tabela e coluna que usa, sem ler nenhuma linha. Ele não compara o número da migração: um banco mais novo que ainda tem tudo seria recusado sem motivo. A migração é executada em um passo separado, nunca dentro do início do serviço.

## Exemplos

Traga os três arquivos, leia e deixe o Alembic comparar os modelos com o banco vazio:

```bash
mkdir migrations
mkdir migrations/versions
cp ../backend-capstone-study-guide/stockhouse/0.2/alembic.ini alembic.ini
cp ../backend-capstone-study-guide/stockhouse/0.2/migrations/env.py migrations/env.py
cp ../backend-capstone-study-guide/stockhouse/0.2/migrations/script.py.mako migrations/script.py.mako
python -m alembic revision --autogenerate --rev-id 0001 -m "first tables"
```

Leia o novo `migrations/versions/0001_first_tables.py`: ele é um rascunho, e quem responde por ele é você. Compare com o do marco, que cria as mesmas tabelas em um formato mais limpo, e fique com o do marco:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.2/migrations/versions/0001_first_tables.py migrations/versions/0001_first_tables.py
```

Antes de aplicar, conserte o `/ready`. Em `app/database.py`, importe `select` no lugar de `text`, `ProgrammingError` ao lado de `SQLAlchemyError` e `Base` de `app.models`. Depois troque `is_ready`:

```python
READY = "ready"


def database_state(engine: Engine) -> str:
    """Say whether this version of the service can work with the database as it is now.

    It asks for the tables and columns that this version uses, not for an exact migration.
    A newer database that still has them is fine.
    """
    try:
        with engine.connect() as connection:
            for table in Base.metadata.sorted_tables:
                connection.execute(select(table).limit(0))
    except ProgrammingError:
        return "database not migrated"
    except SQLAlchemyError:
        return "database unavailable"
    return READY
```

Em `app/main.py`, importe `READY` e `database_state` no lugar de `is_ready` e mude o corpo de `ready`. Em `app/__init__.py`, mude a versão para `0.2.0`:

```python
        state = database_state(request.app.state.engine)
        if state != READY:
            response.status_code = 503
        return {"status": state}
```

Inicie o serviço com `python -m uvicorn app.main:create_app --factory` em outro terminal com o ambiente e o mesmo endereço. Confira com o banco vazio, migre e confira de novo. O serviço fica ligado o tempo todo:

```bash
python ../backend-capstone-study-guide/practice/check.py 0.2 --database-empty
python -m alembic upgrade head
python -m alembic check
python ../backend-capstone-study-guide/practice/check.py 0.2
```

## Resultados esperados

Executado no Linux com PostgreSQL 17 em Docker:

```text
Milestone 0.2, database empty: 0 problem(s).
No new upgrade operations detected.
Milestone 0.2, database running: 0 problem(s).
```

`python -m alembic downgrade base` tira as quatro tabelas, e `/ready` volta a responder `database not migrated`. Subir de novo traz as tabelas de volta, vazias.

`alembic check` compara tabelas, colunas, tipos, índices e chaves estrangeiras. Com esta configuração, ele não compara restrições `CHECK` nem valores padrão. O "no new operations" não é uma promessa de que os dois são iguais.

## Erros comuns

"Target database is not up to date": execute `upgrade head` antes do `check` ou de um novo `--autogenerate`. "No module named 'app'": você não está na pasta `my-stockhouse`. Editar uma migração que outro banco já aplicou: o Alembic vê o mesmo número e não faz nada lá. Escreva uma nova.

## Segurança

`downgrade base` apaga as tabelas com tudo o que há nelas. Hoje isso não faz mal, porque estão vazias. Com dados, `downgrade` não é um desfazer: as linhas não voltam.

## Atividade guiada

No terminal do lab, execute `python tools/sql.py "DROP SCHEMA lab CASCADE; CREATE SCHEMA lab"` e `python -m alembic upgrade head`. Escreva cada previsão antes de executar.

1. Acrescente `barcode: Mapped[str] = mapped_column(String(40))` a `Product` e não escreva nenhuma migração. O que `alembic check` vai dizer? O que `/ready` diria? Desfaça a mudança.
2. Apague da migração a linha com `balances_never_negative`, execute `downgrade base` e `upgrade head` e depois `alembic check`. O que ele diz? Ache um jeito de ver a diferença que ele não vê.
3. Ponha a linha de volta, desça e suba de novo. Depois escreva `docs/decisions/0003-ready-means-the-tables-are-there.md` com as suas palavras, com as opções que você recusou, e acrescente à lista em `docs/decisions/README.md`.

Compare com a [resposta](../answers/README.pt-BR.md#a-primeira-migração). Para saber mais da ferramenta, veja [migrações com Alembic](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m05/alembic-migrations/README.pt-BR.md).

## Resumo

A migração cria as tabelas, os modelos descrevem, e o `check` compara a maior parte dos dois. Leia o que foi gerado e deixe `/ready` dizer se esta versão consegue trabalhar.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Saldo e histórico](../balance-and-history/README.pt-BR.md) · [Próxima: Dados iniciais](../seed-data/README.pt-BR.md)
