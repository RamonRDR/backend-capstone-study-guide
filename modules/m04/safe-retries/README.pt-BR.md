# Repetição segura

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Aceitar o mesmo pedido duas vezes com uma chave e mudar o estoque uma vez só

## Pré-requisitos

[Pedidos simultâneos](../simultaneous-requests/README.pt-BR.md), com o bloqueio no lugar, a pausa removida e todos os testes passando.

## Conceitos

Ana vende 10 lâmpadas, e a rede cai antes da resposta. Funcionou? Se Ana enviar de novo e a primeira tiver funcionado, saem 20 lâmpadas do sistema. Se não enviar, talvez não tenha saído nenhuma. O serviço também não consegue adivinhar: uma segunda venda de 10 pode ser outro cliente.

Só o cliente sabe se é a mesma requisição. Então o cliente dá um nome a ela, uma chave, no cabeçalho `Idempotency-Key`, e repete a chave na repetição. O serviço guarda a chave com a requisição e a resposta dela, na tabela `request_keys`. Isso fecha a segunda questão aberta do M02.

| A chave chega | O serviço |
|---|---|
| Pela primeira vez | Faz o trabalho e guarda a resposta |
| De novo, com a mesma requisição | Não muda nada e dá a resposta guardada |
| De novo, com uma requisição diferente | Recusa com 422, `key-reused` |

O detalhe que decide tudo: a chave e a mudança entram na mesma transação. Ou as duas existem, ou nenhuma. Uma requisição recusada desfaz também a chave dela, então pode ser tentada de novo quando o estoque mudar.

O cabeçalho é opcional, para uma pessoa poder usar o serviço à mão. O custo é que um cliente sem chave não tem proteção, e que a tabela cresce. O nome é conhecido de outras APIs, e um [rascunho da IETF](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) o descreve, mas ainda não é um padrão pronto.

## Exemplos

Agora copie o `tests/test_stock.py` completo do marco e não apague nada. Execute: três testes sobre chaves falham. Em `app/stock.py`, importe `Callable` de `collections.abc` e `RequestKey` de `app.models`. Depois escreva `once` como a primeira função:

```python
def once(session: Session, key: str | None, request: dict, work: Callable[[], dict]) -> dict:
    """Do the work, or give the saved answer when the same key was already used for the same request.

    The key enters in the same transaction as the change. A second request with the same key waits here
    until the first one ends. A refused request leaves no key behind, because everything is undone.
    """
    if key is None:
        return work()
    new = insert(RequestKey).values(key=key, request=request).on_conflict_do_nothing().returning(RequestKey.key)
    if session.scalar(new) is None:
        saved = session.execute(select(RequestKey.request, RequestKey.answer).where(RequestKey.key == key)).one()
        if saved.request != request:
            raise rules.KeyReused("This key was already used for a different request.")
        return saved.answer
    answer = work()
    session.execute(update(RequestKey).where(RequestKey.key == key).values(answer=answer))
    return answer
```

`record_movement` agora entrega o trabalho dela a `once`, dentro da transação:

```python
def record_movement(engine: Engine, sku: str, warehouse: str, reason: str, quantity: int, key: str | None = None) -> dict:
    change = rules.change_for(reason, quantity)

    def work() -> dict:
        movement, balance = change_balance(session, sku, warehouse, change, reason)
        return {"id": movement, "sku": sku, "warehouse": warehouse, "change": change, "reason": reason, "balance": balance}

    with transaction(engine) as session:
        return once(session, key, {"movement": [sku, warehouse, reason, quantity]}, work)
```

E a rota recebe o cabeçalho. `Key` já está definido no começo de `routes.py`:

```python
def record_movement(body: schemas.NewMovement, database: Database, key: Key = None) -> dict:
    return stock.record_movement(database, **body.model_dump(), key=key)
```

Execute os testes, reinicie o serviço, recomece os dados e envie:

```bash
python tools/call.py POST /movements Idempotency-Key=till-1-0042 sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
python tools/call.py POST /movements Idempotency-Key=till-1-0042 sku=LAMP-E27 warehouse=NORTH reason=sale quantity=10
python tools/call.py POST /movements Idempotency-Key=till-1-0042 sku=LAMP-E27 warehouse=NORTH reason=sale quantity=9
python tools/call.py GET /products/LAMP-E27/balances
```

## Resultados esperados

Todos os 100 testes passam. Executado no Linux com PostgreSQL 17 em Docker:

```text
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
422 {"type":"/problems/key-reused","title":"The key belongs to another request","status":422,"detail":"This key was already used for a different request."}
200 {"sku":"LAMP-E27","balances":[{"warehouse":"NORTH","quantity":15,"available":15},{"warehouse":"SOUTH","quantity":0,"available":0}]}
```

As duas primeiras respostas são iguais, até no `id`: existe uma venda. Quando as duas chegam juntas, a segunda espera na inserção da chave até a primeira terminar. Um teste envia a mesma chave 20 vezes ao mesmo tempo, e sai uma lâmpada.

## Erros comuns

Uma chave nova para cada tentativa: o serviço vê duas requisições diferentes. A mesma chave para o dia todo: a segunda venda recebe a resposta da primeira, ou 422. Usar a hora como chave: dois caixas podem escolher o mesmo segundo. Guardar só a chave e não a resposta: o cliente sabe que funcionou, mas não quantas unidades sobraram.

## Segurança

Uma chave não é uma senha e não prova nada sobre quem envia. Mesmo assim, quem repete a chave e o corpo de outra pessoa recebe a resposta dela. Um cliente deve usar um valor difícil de adivinhar, como um UUID. As chaves curtas daqui são só mais fáceis de ler.

## Atividade guiada

1. Perca uma resposta de verdade. Na rota `record_movement`, guarde o resultado em `answer`, acrescente `__import__("time").sleep(11)` e só então devolva. O cliente desiste depois de 10 segundos. Venda 5 cabos com a chave `till-1-0044` e olhe o saldo de `CABLE-10`. Tire a pausa, reinicie e envie o mesmo comando. Preveja cada resultado.
2. Em cada caso, o cliente deve usar a mesma chave ou uma nova? Outro cliente da loja quer as mesmas 10 lâmpadas. A resposta foi 503. A resposta foi 409, e uma compra nova acabou de chegar. A resposta foi 422 porque a quantidade era 0, e agora ela foi corrigida.
3. Uma pessoa da equipe quer salvar a chave em uma transação própria, antes do trabalho, "para ela nunca se perder". O que acontece se o serviço parar entre as duas?
4. Dê a chave também a `transfer` e `reserve` e às rotas delas. Escreva a decisão 0005 e feche a questão em `docs/api.md`. Por que liberar e entregar não precisam de chave?

Compare com a [resposta](../answers/README.pt-BR.md#repetição-segura). Para a ideia geral, veja [chaves de idempotência](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m04/idempotency-keys/README.pt-BR.md).

## Resumo

O cliente dá um nome à requisição, e o serviço lembra o nome e a resposta na mesma transação da mudança. Assim uma repetição não faz mal, e uma recusa pode ser tentada de novo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Pedidos simultâneos](../simultaneous-requests/README.pt-BR.md) · [Próxima: Listas e relatórios](../lists-and-reports/README.pt-BR.md)
