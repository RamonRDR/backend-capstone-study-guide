# Testar pedidos simultâneos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escrever um teste repetível que falha sem o bloqueio e passa com ele

## Pré-requisitos

[Testar o contrato](../testing-the-contract/README.pt-BR.md), com as suas mudanças desfeitas. Agora copie os testes completos do contrato, que também testam a própria ferramenta, e faça um commit:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_contract.py tests/
```

## Conceitos

O teste do M04 envia 20 vendas juntas e espera exatamente 5 aceitas. Parece sólido, mas nada nele faz duas requisições se encontrarem. As threads começam, e o sistema operacional decide quem executa quando. Se nenhum vendedor ler entre a leitura e a escrita de outro, um serviço sem o bloqueio passa. O defeito está lá, e o teste está verde.

Um teste repetível decide a ordem. O próprio teste faz o papel do primeiro vendedor, com uma conexão própria:

1. Bloqueia o saldo de 25 lâmpadas e não termina.
2. Envia a segunda venda pela API, em outra thread.
3. Espera até o PostgreSQL dizer que alguém está bloqueado por esta conexão.
4. Escreve 5 e faz o commit. A segunda venda continua agora e precisa ver 5.

O passo 3 é o coração. Um `sleep` no lugar dele é um palpite sobre a velocidade da máquina.

## Exemplos

Crie `tests/test_simultaneous.py`:

```python
"""Requests that meet. The first tests decide the order themselves, so they do not depend on luck."""
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import text

LAMP = {"sku": "LAMP-E27", "warehouse": "NORTH"}
BALANCE = "FROM balances WHERE product_id = (SELECT id FROM products WHERE sku = 'LAMP-E27') AND quantity = 25 FOR UPDATE"


def wait_for_someone_blocked(connection, seconds=5):
    """Ask PostgreSQL whether a request waits for this connection, in place of guessing a time to sleep."""
    waiting = text("SELECT count(*) FROM pg_locks WHERE NOT granted AND pg_backend_pid() = ANY(pg_blocking_pids(pid))")
    limit = time.monotonic() + seconds
    while time.monotonic() < limit:
        if connection.scalar(waiting):
            return
        time.sleep(0.01)
    raise AssertionError("nobody waited for the lock")


@pytest.mark.parametrize(("path", "body"), [
    ("/movements", LAMP | {"reason": "sale", "quantity": 10}),
    ("/transfers", {"sku": "LAMP-E27", "origin": "NORTH", "destination": "SOUTH", "quantity": 10}),
    ("/reservations", LAMP | {"quantity": 10, "reference": "ORDER-7"})])
def test_a_request_waits_and_then_sees_the_new_balance(shop, engine, path, body):
    """The first seller took 20 of the 25 lamps and did not finish. The second one must not decide with the old 25."""
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        assert first.scalar(text("SELECT quantity " + BALANCE)) == 25
        second = pool.submit(shop.post, path, json=body)
        try:
            wait_for_someone_blocked(first)
            first.execute(text("UPDATE balances SET quantity = 5 WHERE quantity = 25"))
            first.execute(text("INSERT INTO movements (product_id, warehouse_id, change, reason) "
                               "SELECT product_id, warehouse_id, -20, 'sale' FROM balances WHERE quantity = 5"))
        finally:
            first.commit()
        response = second.result(timeout=10)
    assert (response.status_code, response.json().get("available")) == (409, 5)
```

`pg_locks` lista quem espera por um bloqueio, e `pg_blocking_pids` diz quem está na frente. O `finally` libera a segunda requisição mesmo quando a espera falha. Sem ele, o pool esperaria para sempre.

Para ver o que é a sorte, crie um teste só para hoje, em `tests/test_lab.py`. Resta uma lâmpada, e 2 ou 20 vendedores a querem, 20 vezes cada:

```python
import pytest
from concurrent.futures import ThreadPoolExecutor

SALE = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 1}


@pytest.mark.parametrize("run", range(20))
@pytest.mark.parametrize("sellers", [2, 20])
def test_one_unit(shop, sellers, run):
    shop.post("/movements", json=SALE | {"quantity": 24})
    with ThreadPoolExecutor(sellers) as pool:
        codes = list(pool.map(lambda _: shop.post("/movements", json=SALE).status_code, range(sellers)))
    assert codes.count(201) == 1
```

Tudo passa com o bloqueio. Agora remova `.with_for_update()` de `locked_balance`, em `app/stock.py`, e execute os dois arquivos, cada um algumas vezes.

## Resultados esperados

Quantas execuções perceberam a falta do bloqueio, no Linux com PostgreSQL 17 em Docker:

| Teste, sem o bloqueio | Percebeu |
|---|---:|
| 2 vendedores, 1 lâmpada | 1 de 60 |
| 20 vendedores, 1 lâmpada | 39 de 60 |
| O teste do M04: 20 vendedores, 5 lâmpadas | 10 de 10 |
| O teste novo, em cada uma das três operações | 10 de 10 |

O teste do M04 foi bem aqui, em uma máquina. Ninguém promete o mesmo em outra, e as duas primeiras linhas mostram quanto isso depende dos números. O teste novo acha o defeito por construção e ainda diz qual operação esqueceu o bloqueio. Mantenha os dois: o antigo é o Q1 como a Marina o veria.

## Erros comuns

Repetir um teste até passar: um teste que falha às vezes está dizendo algo, então ache o que decide a ordem. Um teste de bloqueio que nunca viu a versão sem o bloqueio: talvez não prove nada. Esperar sem limite: no dia em que o bloqueio sumir, a suíte trava em vez de falhar.

## Segurança

Uma conexão que bloqueia uma linha e nunca termina faz esperar todo mundo que vende aquele produto. No teste, o limite de 5 segundos e o `finally` evitam isso, e tudo acontece no esquema dos testes. Não tente isso em um banco em uso.

## Atividade guiada

1. Ainda sem o bloqueio, os três casos não falham com a mesma mensagem. Qual é diferente, e por quê? Olhe o que cada operação escreve.
2. No teste, troque `wait_for_someone_blocked(first)` por `pass`. Preveja o resultado sem o bloqueio e depois com ele.
3. Desfaça as duas mudanças. Alguém acha a consulta com `pg_blocking_pids` difícil de ler e prefere esta. Tente, com o bloqueio no lugar, e explique o que você vê:

```sql
SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = 'Lock'
```

Apague `tests/test_lab.py`, desfaça tudo e faça o commit do teste novo. Compare com a [resposta](../answers/README.pt-BR.md#testar-pedidos-simultâneos).

## Resumo

Não torça para duas requisições se encontrarem: segure a primeira, espere até a segunda estar mesmo bloqueada e só então continue. E veja o teste falhar sem o bloqueio antes de confiar nele.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Testar o contrato](../testing-the-contract/README.pt-BR.md) · [Próxima: Testar migrações](../testing-migrations/README.pt-BR.md)
