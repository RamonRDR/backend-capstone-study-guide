# Registrar movimentações

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Registrar entradas e saídas e recusar as que quebram uma regra

## Pré-requisitos

[Regras de negócio em um só lugar](../business-rules-in-one-place/README.pt-BR.md), com todas as regras escritas e testadas e o seu `docs/acceptance.md` do M01 aberto.

## Conceitos

Uma venda escreve em dois lugares: o saldo diminui e o histórico ganha uma linha. Você decidiu isso no M02 e viu no M03 o que acontece quando só um deles muda. Agora o serviço precisa tornar isso impossível.

Toda mudança do estoque segue os mesmos passos, em uma transação:

1. Achar o produto e o depósito, ou recusar.
2. Ler o saldo.
3. Perguntar à regra, que dá o novo saldo ou recusa.
4. Gravar o saldo e a movimentação.

Uma função, `change_balance`, faz os quatro, e é a única porta para a tabela `balances`. Ela recebe a sessão e não abre uma. Assim, quem chama decide o que mais pertence à mesma transação. A próxima aula precisa exatamente disso.

Uma recusa é uma exceção que atravessa `transaction`, e a exceção desfaz tudo. Por isso uma requisição recusada não deixa rastro, mesmo que algo já tenha sido gravado.

## Exemplos

Copie três arquivos:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.3/app/catalog.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/routes.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_stock.py tests/
```

`catalog.py` já traz as listas, que a última aula explica. Em `routes.py`, apague tudo a partir de `@router.post("/movements"` até o fim. Em `test_stock.py`, apague tudo a partir de `def test_a_transfer_changes_both_sides` até o fim. As partes voltam aula por aula. Execute os testes, veja as 11 falhas e complete `app/stock.py` abaixo da descrição:

```python
from sqlalchemy import Engine, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app import rules
from app.catalog import product_id, warehouse_id
from app.database import transaction
from app.models import Balance, Movement


def read_balance(session: Session, product: int, warehouse: int) -> int:
    """Read the balance, and start it with 0 when the product was never here."""
    here = {"product_id": product, "warehouse_id": warehouse}
    session.execute(insert(Balance).values(**here, quantity=0).on_conflict_do_nothing())
    return session.scalars(select(Balance.quantity).filter_by(**here)).one()


def change_balance(session: Session, sku: str, code: str, change: int, reason: str) -> tuple[int, int]:
    """Change one balance and add its line to the history. Return the number of the movement and the new balance."""
    product, warehouse = product_id(session, sku), warehouse_id(session, code)
    balance = read_balance(session, product, warehouse)
    after = rules.balance_after(balance, 0, change, sku, code)
    session.execute(update(Balance).filter_by(product_id=product, warehouse_id=warehouse).values(quantity=after))
    movement = session.scalar(insert(Movement).values(
        product_id=product, warehouse_id=warehouse, change=change, reason=reason).returning(Movement.id))
    return movement, after


def record_movement(engine: Engine, sku: str, warehouse: str, reason: str, quantity: int) -> dict:
    change = rules.change_for(reason, quantity)
    with transaction(engine) as session:
        movement, balance = change_balance(session, sku, warehouse, change, reason)
    return {"id": movement, "sku": sku, "warehouse": warehouse, "change": change, "reason": reason, "balance": balance}
```

O `0` em `balance_after` é o número de unidades separadas, o que ninguém ainda consegue fazer. Acrescente a rota ao fim de `app/routes.py`:

```python
@router.post("/movements", status_code=201, response_model=schemas.RecordedMovement, responses=refusals(404, 409, 422))
def record_movement(body: schemas.NewMovement, database: Database) -> dict:
    return stock.record_movement(database, **body.model_dump())
```

JSON dentro de uma linha de comando quebra em alguns shells, então faça um cliente pequeno, `tools/call.py`, e use até o fim do módulo:

```python
"""Send one request to the local service, and print its answer.

    python tools/call.py POST /products sku=PLUG-3 "name=Plug, 3 pins"
"""
import json
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

method, path, *pairs = sys.argv[1:]
body, headers = {}, {"Content-Type": "application/json"}
for pair in pairs:
    name, _, value = pair.partition("=")
    if name == "Idempotency-Key":
        headers[name] = value
    else:
        body[name] = int(value) if value.lstrip("-").isdigit() else value
data = json.dumps(body).encode() if method == "POST" else None
try:
    answer = urlopen(Request("http://127.0.0.1:8000" + path, data, headers, method=method), timeout=10)
except HTTPError as refusal:
    answer = refusal
except TimeoutError:
    raise SystemExit("no answer: did it work or not?")
print(answer.status, answer.read().decode())
```

Crie também `tools/start-again.sql`, para que cada aula comece dos números conhecidos:

```sql
-- Empty every table of the practice database. Then run: python -m app.seed
TRUNCATE products, warehouses, balances, movements, reservations, request_keys RESTART IDENTITY;
```

Execute os testes, reinicie o serviço e venda. Os comandos são os mesmos no PowerShell:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=16
python tools/sql.py queries/what-happened.sql
```

## Resultados esperados

Todos os 78 testes passam. As duas respostas e o histórico, executados no Linux com PostgreSQL 17 em Docker:

```text
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"15 units of LAMP-E27 are available in NORTH.","available":15}
day         reason      change  balance
2026-11-03  purchase    40      40
2026-11-10  sale        -12     28
2026-11-30  correction  -3      25
2026-12-28  sale        -10     15
(4 rows)
```

A venda recusada não aparece em lugar nenhum. Depois de cada teste de `test_stock.py`, uma fixture também executa `disagreements.sql`, a sua consulta do M03, então nenhum teste consegue deixar um saldo sem explicação.

## Erros comuns

Chamar `commit` dentro de `change_balance`: a segunda gravação fica fora da transação. Mudar `balances` em outra função "só desta vez": o histórico perde uma linha. "No module named 'app.stock'" ou uma resposta antiga: o serviço não foi reiniciado. Números diferentes dos da aula: execute `start-again.sql` e o seed.

## Segurança

`start-again.sql` apaga todas as linhas das seis tabelas, no banco de `STOCKHOUSE_DATABASE_URL`. É só para o banco de prática. Nunca guarde um arquivo assim na pasta de um serviço cujo endereço possa apontar para dados reais.

## Atividade guiada

1. Para cada exemplo da retirada no seu `docs/acceptance.md`, escreva o nome do teste que o prova. Quais ainda não têm teste, e o que falta no serviço?
2. Preveja o status de cada requisição e os saldos no final. O interruptor nunca esteve em nenhum depósito:

```bash
python tools/call.py POST /movements sku=SWITCH-1 warehouse=SOUTH reason=purchase quantity=8
python tools/call.py POST /movements sku=SWITCH-1 warehouse=SOUTH reason=correction quantity=-1
python tools/call.py POST /movements sku=SWITCH-1 warehouse=SOUTH reason=sale quantity=-1
python tools/call.py POST /movements sku=SWITCH-1 warehouse=EAST reason=purchase quantity=8
python tools/call.py POST /movements sku=SWITCH-1 warehouse=NORTH reason=sale quantity=1
python tools/sql.py "SELECT * FROM balances ORDER BY product_id, warehouse_id"
```

3. Coloque `raise RuntimeError("the power went out")` entre as duas gravações de `change_balance`, reinicie e venda 5 lâmpadas. O que o cliente recebe, e o que dizem as duas tabelas? Desfaça.
4. Apague a linha que atualiza o saldo e execute `tests/test_stock.py`. O teste da última unidade passa e mesmo assim termina com um erro. Por quê? Desfaça.

Compare com a [resposta](../answers/README.pt-BR.md#registrar-movimentações).

## Resumo

Achar, ler, perguntar à regra, gravar os dois. Uma função faz isso, uma transação segura tudo, e uma recusa desfaz tudo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Regras de negócio em um só lugar](../business-rules-in-one-place/README.pt-BR.md) · [Próxima: Transferências e transações](../transfers-and-transactions/README.pt-BR.md)
