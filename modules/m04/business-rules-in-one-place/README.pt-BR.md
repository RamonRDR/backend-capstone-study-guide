# Regras de negócio em um só lugar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Manter as regras fora das rotas e das consultas para testar cada uma sozinha

## Pré-requisitos

[A primeira fatia completa](../first-complete-slice/README.pt-BR.md), com as duas operações `POST` funcionando.

## Conceitos

"O que está disponível pode sair" vai servir para uma venda, uma transferência, uma reserva e uma entrega. Se cada rota escrever o próprio `if`, logo uma delas esquece as unidades separadas. Se a regra morar no SQL, você precisa de um banco para testar. Então as regras do estoque ganham um arquivo, `app/rules.py`, que recebe valores simples e devolve um valor ou uma recusa.

Nem toda verificação é uma regra. Pergunte o que ela precisa saber:

| A verificação | Precisa saber | Lugar |
|---|---|---|
| A quantidade é um inteiro | O corpo | `schemas.py` |
| Uma venda tem pelo menos 1 unidade, e uma correção pode ser negativa | O que é uma venda | `rules.py` |
| 26 unidades não saem quando há 25 disponíveis | Os números de agora, recebidos como valores | `rules.py` |
| O saldo nunca é negativo, seja quem for que escreva | A linha | A tabela, como última proteção |

Uma recusa é uma exceção chamada `NotEnoughUnits`, e não `HTTPException(409)`. A regra diz o que há de errado com o estoque, e `errors.py` decide como o HTTP diz isso. O custo é mais um arquivo para abrir quando você segue uma requisição.

## Exemplos

Traga os testes das regras e a regra completa das camadas. A segunda também recusa um arquivo de `app` que não tenha uma linha nela, então crie `app/stock.py`, que por enquanto tem só a descrição:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_rules.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_layers.py tests/
```

```python
"""What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
```

Execute `python -m pytest -q tests/test_rules.py`: 18 falhas, uma por caso. Leia os casos antes do código, porque eles são a especificação. Depois acrescente ao fim de `app/rules.py`:

```python
def check_units(quantity: int) -> None:
    if quantity < 1:
        raise InvalidRequest("quantity", "The quantity must be at least 1.")


def change_for(reason: str, quantity: int) -> int:
    """Turn what the client says into the change of the balance."""
    if reason == CORRECTION:
        if quantity == 0:
            raise InvalidRequest("quantity", "A correction must change something.")
        return quantity
    check_units(quantity)
    return quantity if reason == PURCHASE else -quantity


def balance_after(balance: int, reserved: int, change: int, sku: str, warehouse: str) -> int:
    """Whatever leaves must be available, also in a correction: units set aside are not available."""
    available = balance - reserved
    if change < 0 and -change > available:
        raise NotEnoughUnits(f"{available} units of {sku} are available in {warehouse}.", available=available)
    return balance + change
```

`change_for` fecha uma questão do M03, a compra de menos cinco: o cliente nunca escolhe o sinal, exceto em uma correção.

## Resultados esperados

```text
FAILED tests/test_rules.py::test_a_closed_reservation_stays_closed[released]
FAILED tests/test_rules.py::test_a_closed_reservation_stays_closed[delivered]
2 failed, 16 passed in 0.04s
```

As duas que restam são suas. Olhe o tempo: dezesseis situações em poucos centésimos de segundo, sem servidor nem banco, enquanto só os cinco casos de `POST /products` precisaram de cerca de um segundo. Agora plante uma violação, `from fastapi import HTTPException` em `rules.py`, e execute `tests/test_layers.py`:

```text
E       AssertionError: assert ['fastapi.HTT...n', 'fastapi'] == []
FAILED tests/test_layers.py::test_a_layer_does_not_know_the_forbidden_ones[rules.py]
1 failed, 11 passed in 0.04s
```

Remova a linha. Isto foi executado no Linux com PostgreSQL 17 em Docker.

## Erros comuns

Uma regra que lê o saldo sozinha: ela passa a precisar de uma sessão, e o teste, de um banco. Repetir `ge=1` para a quantidade no schema: uma correção pode ser negativa, então o schema precisaria conhecer o motivo. Uma recusa que devolve `False`: quem chama esquece de olhar, e uma exceção não dá para esquecer.

## Segurança

Uma regra em um só lugar também é uma regra que alguém consegue revisar. O texto de uma recusa vai para o cliente, então ele tem só o que o cliente pode saber: aqui, o código que foi enviado e a quantidade disponível.

## Atividade guiada

1. Escreva `check_open(state)` até os dois casos passarem. Uma reserva só pode fechar a partir de `open`, e a recusa leva o `state` atual.
2. Não existe teste para `check_transfer(origin, destination, quantity)`. Pegue as recusas de uma transferência em `docs/acceptance.md`, escolha as que não precisam de banco, escreva o teste delas e depois a função. O campo errado precisa ser citado.
3. Em `balance_after`, troque `-change > available` por `-change >= available` e preveja quais casos falham. Desfaça, use `available = balance` e preveja de novo.
4. Onde fica cada uma: "a `reference` tem no máximo 40 caracteres", "uma entrega precisa de uma reserva aberta", "o depósito existe"?

Compare com a [resposta](../answers/README.pt-BR.md#regras-de-negócio-em-um-só-lugar).

## Resumo

As regras recebem valores e respondem com um valor ou uma recusa. Elas conhecem o estoque, e não o HTTP nem o SQL. Por isso cada uma pode ser testada sozinha, em quase nenhum tempo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: A primeira fatia completa](../first-complete-slice/README.pt-BR.md) · [Próxima: Registrar movimentações](../recording-movements/README.pt-BR.md)
