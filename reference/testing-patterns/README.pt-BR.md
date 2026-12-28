# Padrões de teste

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Formas de provar as regras do Stockhouse, com um PostgreSQL de verdade onde isso importa.

## Risk, level, test

Escolhe onde testar: o nível mais barato que consegue ver o defeito. A ordem é a dos riscos.

**Sintaxe**

```text
| Risk | Level of the test | File |
```

**Exemplo**

```text
| Two sales pass through the same units | Simultaneous requests, with a real PostgreSQL | test_simultaneous.py |
| A rule accepts what it should refuse | The rule alone, without server and database | test_rules.py |
```

**Cuidado:** Testar tudo pela API cria uma suíte lenta que as pessoas param de executar. Testar só partes isoladas nunca vê um bloqueio que falta.

**Aprenda:** [Um plano de testes por risco](../../modules/m06/a-test-plan-by-risk/README.pt-BR.md) · [Documentação](https://docs.pytest.org/en/stable/explanation/anatomy.html)

## @pytest.mark.parametrize

Executa o mesmo teste para cada linha de uma tabela, e cada linha passa ou falha sozinha.

**Sintaxe**

```python
@pytest.mark.parametrize(("INPUT", "EXPECTED"), [(1, 2), (3, 4)])
def test_name(INPUT, EXPECTED): ...
```

**Exemplo**

```python
# tests/test_rules.py
@pytest.mark.parametrize(("balance", "reserved", "change", "after"), [
    (25, 0, -10, 15), (25, 0, -25, 0), (25, 20, -5, 20), (0, 0, 40, 40), (25, 25, 1, 26)])
def test_what_is_available_may_leave(balance, reserved, change, after):
    assert rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH") == after
```

**Cuidado:** Escreva o valor esperado à mão. Uma fórmula copiada do código repete o erro dele.

**Aprenda:** [Testar as regras](../../modules/m06/testing-the-rules/README.pt-BR.md) · [Documentação](https://docs.pytest.org/en/stable/how-to/parametrize.html)

## pytest.raises

Prova que uma regra recusa e permite verificar o que a recusa diz.

**Sintaxe**

```python
with pytest.raises(ERROR) as refusal:
    ...
```

**Exemplo**

```python
# tests/test_rules.py
with pytest.raises(rules.NotEnoughUnits) as refusal:
    rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH")
assert refusal.value.extra == {"available": available}
```

**Cuidado:** Ele também aceita as subclasses do erro. Com `Refusal`, qualquer recusa passaria, então use a classe exata.

**Aprenda:** [Regras de negócio em um só lugar](../../modules/m04/business-rules-in-one-place/README.pt-BR.md) · [Documentação](https://docs.pytest.org/en/stable/how-to/assert.html#assertions-about-expected-exceptions)

## TRUNCATE ... RESTART IDENTITY

Dá a cada teste tabelas vazias, com os números começando em 1, sem executar as migrações de novo.

**Sintaxe**

```sql
TRUNCATE table_name, table_name RESTART IDENTITY
```

**Exemplo**

```python
# tests/conftest.py, shortened
names = ", ".join(table.name for table in Base.metadata.sorted_tables)
with shared_engine.begin() as connection:
    connection.execute(text(f"TRUNCATE {names} RESTART IDENTITY"))
```

**Cuidado:** Ele apaga tudo nessas tabelas. A suíte o executa só em um esquema próprio, nunca nos dados que você carregou.

**Aprenda:** [Testar com o PostgreSQL](../../modules/m06/testing-with-postgresql/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/sql-truncate.html)

## Check after every test

Procura uma discordância entre saldo e histórico depois de cada teste do estoque, mesmo onde ninguém pensou nisso.

**Sintaxe**

```python
@pytest.fixture(autouse=True)
def name():
    yield
    assert ...
```

**Exemplo**

```python
# tests/test_stock.py
@pytest.fixture(autouse=True)
def the_history_explains_every_balance(session):
    yield
    session.rollback()
    assert session.execute(text(DISAGREEMENTS)).all() == []
```

**Cuidado:** `autouse` vale só no próprio arquivo, ou em toda parte se estiver em `conftest.py`. Sem `rollback`, uma transação que o teste deixou quebrada faria a própria conferência falhar.

**Aprenda:** [Registrar movimentações](../../modules/m04/recording-movements/README.pt-BR.md) · [Documentação](https://docs.pytest.org/en/stable/how-to/fixtures.html#autouse-fixtures-fixtures-you-don-t-have-to-request)

## Contract test

Falha quando o código quebra o que `contract.json` prometeu ou quando uma mudança compatível não foi salva ali.

**Sintaxe**

```python
assert breaking_changes(promised, current()) == []
assert current() == promised
```

**Exemplo**

```text
Two breaking changes that the test plants, and what it finds
POST /transfers is gone
POST /movements 201: the field balance is gone
```

**Cuidado:** Ele compara a descrição, não o comportamento. Uma operação que mantém os campos e responde um número errado passa aqui.

**Aprenda:** [Testar o contrato](../../modules/m06/testing-the-contract/README.pt-BR.md) · [Documentação](https://fastapi.tiangolo.com/how-to/extending-openapi/)

## Test that holds the lock

Repete uma corrida sem depender da sorte: o teste bloqueia a linha, espera a requisição ficar parada e só então a libera.

**Sintaxe**

```text
1. Lock the row in the test.
2. Start the request in another thread.
3. Ask PostgreSQL whether it waits.
4. Change the row, commit and read the answer.
```

**Exemplo**

```python
# tests/test_simultaneous.py, shortened
assert first.scalar(text("SELECT quantity " + BALANCE)) == 25
second = pool.submit(shop.post, path, json=body)
wait_for_someone_blocked(first)
first.execute(text("UPDATE balances SET quantity = 5 WHERE quantity = 25"))
```

**Cuidado:** Não use um `sleep` fixo para adivinhar o momento. Em uma máquina lenta, o teste passaria ou falharia por sorte.

**Aprenda:** [Testar pedidos simultâneos](../../modules/m06/testing-simultaneous-requests/README.pt-BR.md) · [Documentação](https://docs.pytest.org/en/stable/explanation/flaky.html)

## Old rows before a migration

Testa uma migração como ela roda na loja: vá para uma versão antiga, insira linhas, suba e confira.

**Sintaxe**

```python
command.upgrade(alembic, "OLD")
# insert rows
command.upgrade(alembic, "head")
# compare the rows
```

**Exemplo**

```python
# tests/test_migrations.py, shortened
command.upgrade(alembic, version)
with scratch.begin() as connection:
    connection.execute(text(OLD_DATA))
command.upgrade(alembic, "head")
with scratch.connect() as connection:
    assert history(connection) == HISTORY
```

**Cuidado:** Uma migração que só passa em tabelas vazias prova pouco. Tabelas reais têm linhas que quebram a regra nova.

**Aprenda:** [Testar migrações](../../modules/m06/testing-migrations/README.pt-BR.md) · [Documentação](https://alembic.sqlalchemy.org/en/latest/tutorial.html#running-our-first-migration)

## tools/judge.py

Planta um defeito por vez em uma cópia do projeto e vê se a suíte percebe. Nunca altera os seus arquivos.

**Sintaxe**

```bash
python tools/judge.py
python tools/judge.py "PART OF THE NAME"
```

**Exemplo**

```text
python tools/judge.py "a lock"
caught  the balance is read without a lock
        FAILED tests/test_simultaneous.py::test_a_request_waits_and_then_sees_the_new_balance[/movements-body0]
caught  the state of a reservation is read without a lock
        FAILED tests/test_simultaneous.py::test_a_reservation_is_delivered_once_by_twenty_requests
2 of 2 defects caught.
```

**Cuidado:** Um defeito percebido pelo teste errado não é boa notícia. Leia o nome do teste que falhou.

**Aprenda:** [Avaliar a suíte](../../modules/m06/judging-the-suite/README.pt-BR.md) · [Documentação](https://docs.pytest.org/en/stable/reference/exit-codes.html)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Verificações de acesso e segurança](../access-and-security-checks/README.pt-BR.md) · [Próxima: Comandos de container e pipeline](../container-and-pipeline-commands/README.pt-BR.md)
