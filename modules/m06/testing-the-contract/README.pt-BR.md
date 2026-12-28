# Testar o contrato

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Detectar uma mudança que quebra a API antes que um cliente a encontre

## Pré-requisitos

[Testar com o PostgreSQL](../testing-with-postgresql/README.pt-BR.md), com a suíte nova passando e tudo em commits. Esta aula não precisa de banco.

## Conceitos

Alguém da Lumen escreve um pequeno programa para o caixa, e ele lê o campo `balance` de cada venda. No mês seguinte você renomeia esse campo, muda os testes junto, e tudo passa. O programa do caixa para. Os seus testes não o protegeram, porque mudaram junto com o código.

Falta uma cópia da promessa que não acompanhe o código sozinha. O FastAPI já escreve o contrato. Se você o guardar em um arquivo do repositório, `contract.json`, duas perguntas podem ser respondidas sem iniciar nada:

- **O código cumpre a promessa?** Algo que um cliente usa hoje sumiu, mudou de tipo ou agora exige mais. Isso é uma mudança que quebra.
- **A promessa está em dia?** Algo foi acrescentado. Ninguém quebra, mas o arquivo precisa dizer isso.

O custo é mais um passo em cada mudança da API, e a ideia é essa. Uma promessa nova vira uma decisão que aparece na revisão, e não um acidente.

## Exemplos

Traga a ferramenta do marco, guarde a promessa de hoje e compare:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tools/contract.py tools/
python tools/contract.py save
python tools/contract.py
```

Leia a função `breaking_changes` da ferramenta: ela percorre o contrato antigo e procura cada parte no novo. Depois crie `tests/test_contract.py`, com um teste para cada pergunta:

```python
"""The promise in contract.json against the code of today. No database is needed."""
import json

import pytest

from tools.contract import PROMISED, breaking_changes, current


@pytest.fixture(scope="module")
def promised():
    return json.loads(PROMISED.read_text(encoding="utf-8"))


def test_the_code_keeps_the_promise(promised):
    assert breaking_changes(promised, current()) == []


def test_the_promise_is_up_to_date(promised):
    """A compatible change also needs a new promise: python tools/contract.py save"""
    assert current() == promised
```

Faça o commit de `contract.json`, da ferramenta e dos testes. Agora faça duas mudanças erradas, uma por vez, e execute a ferramenta e os testes depois de cada uma. Em `app/schemas.py`, `expires_in` de `LoggedIn` vira `str` no lugar de `int`. Em `app/routes.py`, a rota de transferências perde o 409 e passa a dizer `refusals(404, 422)`.

## Resultados esperados

As duas respostas da ferramenta, executada no Linux:

```text
POST /login 200: the type of expires_in changed
1 breaking change(s).

POST /transfers: the status 409 is gone
1 breaking change(s).
```

Os dois testes falham nas duas vezes, em 0,1 s. A segunda mudança é sutil: o serviço ainda responde 409, e só o contrato esqueceu. Quem escrever um cliente novo a partir do contrato não vai se preparar para uma recusa que virá.

A mesma ferramenta também conta uma história real. Comparando os contratos dos marcos 0.3 e 0.4, ela achou 22 mudanças que quebram: 11 operações que agora pedem login e 11 limites novos. Elas estavam certas e foram feitas de propósito antes do 1.0. A ferramenta não as proíbe. Ela faz você dizê-las em voz alta.

## Erros comuns

Executar `save` porque um teste está vermelho: isso apaga a promessa que o teste protegia, então execute antes a comparação e leia. Guardar no pipeline, automaticamente: a promessa volta a seguir o código, e ninguém decide. Comparar só o texto dos dois arquivos: um campo opcional novo e um campo removido parecem igualmente graves.

## Segurança

`contract.json` vai para o repositório, então leia uma vez: exemplos e descrições só podem ter dados inventados, e nenhum endereço ou nome de máquina real. Ele mostra quais operações existem, o que `/openapi.json` já faz.

## Atividade guiada

Desfaça as duas mudanças. Para cada uma das novas abaixo, preveja o que a ferramenta diz e qual dos dois testes falha. Depois tente e desfaça.

1. `MOST = 100_000` em `app/schemas.py`.
2. Uma linha nova em `NewTransfer`: `note: Name | None = None`.
3. Um quarto estado, `"expired"`, na lista de `Reservation`.
4. A descrição de `expires_in` vira `"In minutes."`, e o serviço vai enviar minutos.

Quais das quatro você aceitaria com um `save`, e o que faria com as outras? Compare com a [resposta](../answers/README.pt-BR.md#testar-o-contrato).

## Resumo

Mantenha a promessa em um arquivo que só muda quando alguém decide. Uma ferramenta acha o que sumiu ou exige mais, e uma pessoa ainda lê a diferença, porque uma ferramenta não entende significado.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Testar com o PostgreSQL](../testing-with-postgresql/README.pt-BR.md) · [Próxima: Testar pedidos simultâneos](../testing-simultaneous-requests/README.pt-BR.md)
