# Testar com o PostgreSQL

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Dar a cada teste um estado limpo em um PostgreSQL real sem recriar o banco

## Pré-requisitos

[Testar as regras](../testing-the-rules/README.pt-BR.md), com `tests/test_lab.py` apagado e tudo em commits.

## Conceitos

Todo teste precisa saber o que há nas tabelas quando começa. Até agora, cada um recebia um esquema novo, executava todas as migrações e o apagava no fim. Isso é muito seguro e lento, e cada migração nova deixa todos os testes mais lentos. Quando uma suíte é lenta, as pessoas a executam menos.

Existem três outros caminhos:

| Caminho | Por que serve ou não |
|---|---|
| Executar cada teste em uma transação e desfazê-la | O mais rápido. Mas o serviço abre as próprias transações, e duas requisições simultâneas só veem dados confirmados com commit |
| SQLite em memória | Sem servidor. Mas os bloqueios e parte do SQL seriam outros, e são eles que precisamos provar |
| Migrar uma vez e esvaziar as tabelas antes de cada teste | O mesmo PostgreSQL e commits reais. Alguém precisa lembrar de todas as tabelas |

O último serve. A limpeza acontece **antes** do teste, não depois. Cada teste prepara o próprio terreno e não confia que o anterior o deixou em ordem.

## Exemplos

Copie o `conftest.py` pronto e o `test_database.py` sem os dois testes de migrações:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/conftest.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_database.py tests/
```

Estas são as duas partes que importam. `scope="session"` executa a primeira uma vez só em toda a execução:

```python
@pytest.fixture(scope="session")
def url() -> Iterator[str]:
    """The tables, created by the migrations only once."""
    with new_schema(SCHEMA) as url, pytest.MonkeyPatch.context() as patch:
        patch.setenv(DATABASE_URL, url)
        command.upgrade(Config(CONFIG), "head")
        yield url


@pytest.fixture
def engine(shared_engine: Engine) -> Engine:
    names = ", ".join(table.name for table in Base.metadata.sorted_tables)
    with shared_engine.begin() as connection:
        connection.execute(text(f"TRUNCATE {names} RESTART IDENTITY"))
    return shared_engine
```

Dois testes usavam os nomes antigos. Em `tests/test_access.py`, o último argumento de `test_the_command_adds_and_disables` muda de `alembic` para `url`. Em `tests/test_limits.py`, o teste de um defeito do serviço recebe `(shop, url, monkeypatch)` e usa `Settings(url)`.

As migrações são a exceção: precisam de um esquema sem tabelas. Crie `tests/test_migrations.py`. O outro teste antigo, de descer e subir de novo, volta para lá em [Testar migrações](../testing-migrations/README.pt-BR.md):

```python
"""The migrations with data already in the tables, which is how they run in the shop."""
from alembic import command


def test_the_migrations_and_the_models_agree(alembic):
    command.upgrade(alembic, "head")
    command.check(alembic)
```

## Resultados esperados

Antes e depois, na mesma máquina, com Linux e PostgreSQL 17 em Docker:

```text
151 passed in 28.28s
150 passed in 12.63s
```

Em várias execuções, a suíte antiga levou de 25 a 28 s e a nova, de 12 a 14 s. Em dois testes vizinhos dá para ver o motivo. O primeiro paga as migrações, e o segundo, só a limpeza e os dados de exemplo:

```text
0.23s setup    tests/test_stock.py::test_the_last_unit_can_be_sold
0.03s setup    tests/test_stock.py::test_a_refused_sale_changes_nothing
```

## Erros comuns

Escrever os nomes das tabelas à mão: a próxima tabela é esquecida, por isso a lista vem dos modelos. Um teste que precisa das linhas do anterior: ele passa na execução completa e falha sozinho. `TRUNCATE` com uma requisição ainda aberta: ele precisa das tabelas só para si e espera, então um teste que deixa uma conexão aberta pode travar a suíte.

## Segurança

`TRUNCATE` apaga todas as linhas das tabelas que cita, sem perguntar. Aqui é seguro só porque o endereço leva o esquema `stockhouse_tests`. Nunca escreva uma fixture assim com o endereço puro de um banco: um dia a variável vai apontar para dados reais.

## Atividade guiada

Quebre a fixture nova e preveja cada resultado antes de executar. Desfaça cada mudança.

1. Uma tabela que ninguém limpa: acrescente `if table.name != "request_keys"` dentro do `join`, depois de `sorted_tables`. Execute a suíte inteira. Depois execute só `python -m pytest -q -k key_belongs`.
2. O mesmo com `"movements"`.
3. Remova `RESTART IDENTITY`. O que o resultado diz sobre os seus testes?
4. Execute a suíte em dois terminais ao mesmo tempo. Depois dê a um deles um esquema próprio, com uma das linhas abaixo, e repita. A primeira linha é para o Bash, e a segunda, para o PowerShell. Feche esse terminal no final.

```bash
export STOCKHOUSE_TEST_SCHEMA=stockhouse_second
```

```powershell
$env:STOCKHOUSE_TEST_SCHEMA = "stockhouse_second"
```

5. Escreva `docs/decisions/0007-one-database-for-the-suite.md` com as opções, o motivo e o preço, e acrescente à lista.

Compare com a [resposta](../answers/README.pt-BR.md#testar-com-o-postgresql). O mesmo assunto com SQLite está em [testando com um banco isolado](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m07/database-tests/README.pt-BR.md).

## Resumo

Prepare a parte cara uma vez e limpe a parte barata antes de cada teste. Mantenha o PostgreSQL real, tire a lista de tabelas dos modelos e dê a cada execução um esquema próprio.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Testar as regras](../testing-the-rules/README.pt-BR.md) · [Próxima: Testar o contrato](../testing-the-contract/README.pt-BR.md)
