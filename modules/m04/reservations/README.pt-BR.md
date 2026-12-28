# Reservas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Modelar uma reserva pelos estados dela e permitir só as mudanças válidas entre eles

## Pré-requisitos

[Transferências e transações](../transfers-and-transactions/README.pt-BR.md), com a transferência consertada e todos os testes passando.

## Conceitos

Um cliente vem na sexta-feira buscar 20 lâmpadas. Elas continuam na prateleira, e ninguém pode vendê-las. Uma reserva é essa promessa. O difícil é que ela muda com o tempo, e algumas mudanças não fazem sentido, como entregar duas vezes.

Então dê estados a ela e escreva toda mudança que é válida. Tudo o que está fora da tabela é recusado:

| De | Para | O que acontece com o estoque |
|---|---|---|
| Nada | `open` | O saldo fica igual, e as unidades deixam de estar disponíveis |
| `open` | `released` | As unidades voltam a estar disponíveis |
| `open` | `delivered` | As unidades saem, e o histórico ganha uma venda |

Disponível é o saldo menos as reservas abertas. Isso é calculado a cada requisição e nunca guardado, então não existe um terceiro número que possa discordar. O custo é uma soma a mais de cada vez, e o índice das reservas abertas a mantém pequena.

## Exemplos

Copie `tests/test_stock.py` de novo e apague a partir de `def test_a_repeated_request_changes_the_stock_once` até o fim. Em `app/stock.py`, importe `func` de `sqlalchemy`, e `Product`, `Reservation` e `Warehouse` de `app.models`. Acrescente esta função acima de `change_balance`:

```python
def reserved_units(session: Session, product: int, warehouse: int) -> int:
    return session.scalar(select(func.coalesce(func.sum(Reservation.quantity), 0)).filter_by(
        product_id=product, warehouse_id=warehouse, state=rules.OPEN))
```

Dentro de `change_balance`, o `0` da regra vira o número real. Agora vendas, transferências e correções respeitam as reservas, com uma mudança só:

```python
    after = rules.balance_after(balance, reserved_units(session, product, warehouse), change, sku, code)
```

Para separar unidades, pergunte à mesma regra se elas poderiam sair e registre a promessa no lugar da mudança:

```python
def reserve(engine: Engine, sku: str, warehouse: str, quantity: int, reference: str) -> dict:
    rules.check_units(quantity)
    with transaction(engine) as session:
        place = {"product_id": product_id(session, sku), "warehouse_id": warehouse_id(session, warehouse)}
        balance = read_balance(session, *place.values())
        # The balance does not change. The rule only says whether these units could leave.
        rules.balance_after(balance, reserved_units(session, *place.values()), -quantity, sku, warehouse)
        number = session.scalar(insert(Reservation).values(
            **place, quantity=quantity, reference=reference).returning(Reservation.id))
    return {"id": number, "sku": sku, "warehouse": warehouse, "quantity": quantity,
            "reference": reference, "state": rules.OPEN}
```

Depois copie o fim do `app/stock.py` do marco, a partir de `def read_reservation`. As duas primeiras funções só leem. A última é a tabela de estados em código:

```python
def close_reservation(engine: Engine, number: int, state: str) -> dict:
    """Release or deliver. The state is the protection against a repetition: only one request finds it open."""
    with transaction(engine) as session:
        found = read_reservation(session, number, lock=True)
        rules.check_open(found["state"])
        session.execute(update(Reservation).where(Reservation.id == number).values(state=state))
        if state == rules.DELIVERED:
            # From here on these units are not set aside any more, so they are available to leave.
            change_balance(session, found["sku"], found["warehouse"], -found["quantity"], rules.SALE)
        return found | {"state": state}
```

A próxima aula explica o `lock=True`. Em `app/routes.py`, acrescente a primeira rota e copie as três últimas do marco, a partir de `@router.get("/reservations/{id}"` até o fim:

```python
@router.post("/reservations", status_code=201, response_model=schemas.Reservation, responses=refusals(404, 409, 422))
def reserve(body: schemas.NewReservation, database: Database) -> dict:
    return stock.reserve(database, **body.model_dump())
```

```bash
python -m pytest -q
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/call.py POST /reservations sku=LAMP-E27 warehouse=NORTH quantity=20 reference=ORDER-7
python tools/call.py GET /products/LAMP-E27/balances
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
```

## Resultados esperados

Todos os 92 testes passam. Reinicie o serviço antes dos três últimos comandos. Executado no Linux com PostgreSQL 17 em Docker:

```text
201 {"sku":"LAMP-E27","warehouse":"NORTH","quantity":20,"reference":"ORDER-7","id":1,"state":"open"}
200 {"sku":"LAMP-E27","balances":[{"warehouse":"NORTH","quantity":25,"available":5},{"warehouse":"SOUTH","quantity":0,"available":0}]}
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"5 units of LAMP-E27 are available in NORTH.","available":5}
```

A prateleira tem 25, e quem vende pode oferecer 5. Este é o exemplo com que a revisão no papel do M02 achou um buraco nos passos de uma retirada.

## Erros comuns

Tirar as unidades do saldo ao separá-las: a prateleira e o sistema discordam até sexta-feira, e a liberação precisa de uma movimentação inventada. Duas colunas, `is_released` e `is_delivered`: elas permitem que as duas sejam verdadeiras, e um só `state` não permite. Apagar uma reserva fechada: ninguém consegue dizer o que aconteceu com o pedido.

## Segurança

`reference` guarda o número de um pedido, nunca o nome ou o telefone do cliente. O schema diz isso no contrato, mas não consegue conferir. Se alguém escrever um nome ali, ele chega a todos os backups.

## Atividade guiada

1. Preencha a resposta de cada operação para cada estado e prove duas células com `tools/call.py`:

| Estado agora | Liberar | Entregar |
|---|---|---|
| `open` | | |
| `released` | | |
| `delivered` | | |

2. Em `close_reservation`, mova para baixo do `if` a linha que atualiza o estado. Preveja o que responde uma entrega de 20 com 25 na prateleira e depois execute os testes. Desfaça.
3. O Norte tem 25 lâmpadas, 20 delas separadas. Alguém conta a prateleira e acha só 19. O que o serviço responde a uma correção de -6? Está certo? Diga o que a pessoa precisa fazer e registre a escolha.
4. O seu `docs/api.md` diz ao cliente que recebe `reservation-closed` para ler a reserva de novo. Quais duas coisas de hoje melhoram esse conselho? Corrija a página.

Compare com a [resposta](../answers/README.pt-BR.md#reservas).

## Resumo

Liste os estados e as mudanças válidas e recuse todo o resto com o estado atual na resposta. Unidades separadas ficam no saldo e não estão disponíveis, para nenhum tipo de saída.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Transferências e transações](../transfers-and-transactions/README.pt-BR.md) · [Próxima: Pedidos simultâneos](../simultaneous-requests/README.pt-BR.md)
