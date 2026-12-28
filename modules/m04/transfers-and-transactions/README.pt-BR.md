# Transferências e transações

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Mover estoque entre depósitos de modo que os dois lados mudem ou nenhum mude

## Pré-requisitos

[Registrar movimentações](../recording-movements/README.pt-BR.md), com as suas mudanças desfeitas e todos os testes passando.

## Conceitos

O `docs/api.md` ainda tem uma questão aberta do M02: qual é o motivo das duas movimentações de uma transferência? Uma opção não precisa de nada novo: uma venda no Norte e uma compra no Sul. Então pergunte o que o relatório de novembro diria. Dez lâmpadas que só mudaram de prateleira contariam como vendidas, e a Marina decide o que comprar com esse número.

Então uma transferência ganha o próprio motivo, `transfer`. A migração 0003 já faz a tabela aceitar esse valor. O cliente não pode enviá-lo para `POST /movements`, porque uma movimentação sozinha seria meia transferência. Só `POST /transfers` grava esse motivo, sempre em pares.

O R4 diz que os dois lados mudam ou nenhum muda. Cada lado já tem uma função segura, `change_balance`. Mas dois passos seguros não fazem uma operação segura. O que os torna um só é a transação em volta dos dois.

## Exemplos

Copie `tests/test_stock.py` do marco de novo e desta vez apague a partir de `def test_units_set_aside_stay_in_the_balance` até o fim. Acrescente a rota:

```python
@router.post("/transfers", status_code=201, response_model=schemas.RecordedTransfer, responses=refusals(404, 409, 422))
def transfer(body: schemas.NewTransfer, database: Database) -> dict:
    return stock.transfer(database, **body.model_dump())
```

Agora uma versão errada de propósito, no fim de `app/stock.py`. Ela abre uma transação para cada lado:

```python
def transfer(engine: Engine, sku: str, origin: str, destination: str, quantity: int) -> dict:
    rules.check_transfer(origin, destination, quantity)
    changes = {origin: -quantity, destination: quantity}
    balances = {}
    for code in changes:
        with transaction(engine) as session:
            balances[code] = change_balance(session, sku, code, changes[code], rules.TRANSFER)[1]
    return {"sku": sku, "quantity": quantity, "origin": origin, "destination": destination,
            "origin_balance": balances[origin], "destination_balance": balances[destination]}
```

Execute os testes. Depois reinicie o serviço, recomece os dados e mova 10 lâmpadas para um depósito que não existe:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/call.py POST /transfers sku=LAMP-E27 origin=NORTH destination=EAST quantity=10
python tools/call.py GET /products/LAMP-E27/balances
python tools/sql.py queries/disagreements.sql
```

Conserte: uma transação, e o laço dentro dela. Estas linhas substituem as que vão de `balances = {}` até o fim do laço:

```python
    with transaction(engine) as session:
        balances = {code: change_balance(session, sku, code, changes[code], rules.TRANSFER)[1] for code in changes}
```

## Resultados esperados

Com a versão errada, executada no Linux com PostgreSQL 17 em Docker:

```text
FAILED tests/test_stock.py::test_a_refused_transfer_changes_neither_side[10-NORTH-EAST-expected2]
1 failed, 16 passed in 3.40s

404 {"type":"/problems/not-found","title":"Not found","status":404,"detail":"There is no warehouse EAST."}
200 {"sku":"LAMP-E27","balances":[{"warehouse":"NORTH","quantity":15,"available":15},{"warehouse":"SOUTH","quantity":0,"available":0}]}
product_id  warehouse_id  balance  history
(0 rows)
```

O cliente lê "recusado", e dez lâmpadas sumiram. Nem `disagreements.sql` acha algo: o Norte tem 15, e o histórico dele explica 15. Cada lado está certo sozinho, e o par está errado. Só uma das cinco transferências recusadas nos testes mostra isso, a que falha no segundo lado. Um teste com 26 unidades falha no primeiro lado e não muda nada nas duas versões.

Depois do conserto, todos os 84 testes passam, e a mesma requisição deixa o Norte com 25.

## Erros comuns

Testar só a recusa que vem primeiro: escolha uma que falhe depois de algo ter sido gravado. "Desfazer" por código, com uma terceira movimentação que devolve as lâmpadas: esse código também pode falhar, e o banco já sabe desfazer. Chamar `record_movement` duas vezes: ela abre a própria transação, então é a versão errada de novo.

## Segurança

Depois da primeira transferência, `alembic downgrade 0002` termina com um erro, porque a tabela antiga não tem o motivo `transfer`. É de propósito: a alternativa seria apagar histórico. Leia o que uma migração faz na volta antes de contar com ela.

## Atividade guiada

1. Volte à versão errada e perca 10 lâmpadas de novo. Escreva uma consulta que ache meias transferências, já que `disagreements.sql` não consegue. Depois conserte o código, recomece os dados, faça uma transferência correta para o Sul e confira que a consulta não devolve nada.
2. Envie uma movimentação com `reason=transfer`. Qual camada recusa, e por que não só a tabela?
3. Feche a questão aberta em `docs/api.md` e em `docs/domain.md`. Registre a opção que você recusou como uma escolha pequena.

Compare com a [resposta](../answers/README.pt-BR.md#transferências-e-transações). Para praticar mais só a ideia, veja [transações](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m07/transactions/README.pt-BR.md).

## Resumo

O que precisa acontecer junto fica dentro de uma transação, e quem chama decide o tamanho dela. Prove com uma falha no segundo passo e olhe os dois lados depois.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Registrar movimentações](../recording-movements/README.pt-BR.md) · [Próxima: Reservas](../reservations/README.pt-BR.md)
