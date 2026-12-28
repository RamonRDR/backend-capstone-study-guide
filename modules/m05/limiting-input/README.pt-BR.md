# Limitar o que entra

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Definir limites de tamanho, faixa e campos desconhecidos e recusar o resto com um erro útil

## Pré-requisitos

[Permissão em cada operação](../permission-on-each-operation/README.pt-BR.md), com os testes passando e o serviço reiniciado.

## Conceitos

O login diz quem está chamando. Ele não diz que o que a pessoa envia faz sentido. Quem tem permissão também segura uma tecla por tempo demais, e um programa também tem defeitos. Sem limites, quem diz "não" primeiro é o PostgreSQL, e a reclamação dele vira um 500: "o serviço quebrou", quando a verdade é "a sua requisição está errada".

Verifique cada entrada de quatro jeitos:

| Pergunta | Limite no Stockhouse |
|---|---|
| Que tamanho tem o corpo? | 16 KiB, recusado antes de ser lido |
| Que tamanho tem o número? | 1000000 de unidades em uma requisição |
| Que caracteres um texto pode ter? | Um padrão para os códigos, e nenhum caractere de controle nos nomes |
| Conhecemos este campo? | Um campo desconhecido é recusado |

O último parece severo. Mas, se um cliente envia `discount` e o serviço ignora em silêncio, esse cliente acredita em um desconto que nunca existiu. O custo de recusar é que um serviço antigo recusa um cliente mais novo que envia mais campos. Antes do 1.0, com um só cliente, é uma boa troca.

## Exemplos

Primeiro quebre o seu serviço. Salve isto como `strange.py`:

```python
"""Send strange values to your own service, and show only the end of each answer."""
from call import log_in, send

token = log_in("marina")
sale = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 1}
cases = {
    "13 digits": ("POST", "/movements", sale | {"reason": "purchase", "quantity": 10**12}),
    "a NUL in the code": ("POST", "/movements", sale | {"sku": "LAMP\x00"}),
    "a NUL in the address": ("GET", "/products/LAMP%00/balances", None),
    "an unknown field": ("POST", "/movements", sale | {"discount": 5}),
    "a number between quotes": ("POST", "/movements", sale | {"quantity": "1"}),
    "a body of 100 kB": ("POST", "/movements", sale | {"note": "x" * 100_000}),
}
for name, (method, path, body) in cases.items():
    status, answer = send(method, path, body, token)
    print(f"{name}: {status} {answer[-90:]}")
```

Execute `python strange.py` e guarde o resultado. Depois copie os limites e leia o topo de `app/schemas.py`:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/app/schemas.py app/schemas.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_limits.py tests/test_limits.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_stock.py tests/test_stock.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_layers.py tests/test_layers.py
```

```python
MOST = 1_000_000  # more than any shelf of Lumen holds, and far from the limit of the column


class Body(BaseModel):
    """What a client sends. An unknown field is an error, and "10" is not the number 10."""
    model_config = ConfigDict(extra="forbid", strict=True)
```

O que entra agora herda de `Body`, e o que sai não. O tamanho do corpo precisa de outro lugar, antes da leitura. Crie `app/limits.py`:

```python
"""Refuse a body that is too large before reading it."""
from starlette.types import ASGIApp, Receive, Scope, Send

from app.errors import problem

LARGEST = 16 * 1024


class BodyLimit:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        refusal = None
        if scope["type"] == "http":
            headers = dict(scope["headers"])
            if b"transfer-encoding" in headers:
                refusal = problem("length-required", 411, "The size is missing", "Send the header Content-Length.")
            elif int(headers.get(b"content-length", b"0")) > LARGEST:
                refusal = problem("too-large", 413, "The body is too large", f"The limit is {LARGEST} bytes.")
        await (refusal or self.app)(scope, receive, send)
```

Em `app/main.py`, importe `BodyLimit` e escreva `app.add_middleware(BodyLimit)` antes dos routers. O endereço e os cabeçalhos também carregam valores. Em `app/routes.py`, mude `Key` e `Number` e acrescente os outros três:

```python
LAST_ID = 2**31 - 1  # the largest number of an integer column
After = Annotated[int | None, Query(ge=1, le=LAST_ID)]
Key = Annotated[str | None, Header(alias="Idempotency-Key", max_length=80, pattern=r"^[!-~]+$",
                                   description="The same value in each repetition of the same request.")]
Number = Annotated[int, Path(alias="id", ge=1, le=LAST_ID)]
SkuInPath = Annotated[schemas.Sku, Path()]
```

Use-os nas funções:

- `add_product` e `add_warehouse` recebem `schemas.NewProduct` e `schemas.NewWarehouse`.
- `list_balances` e `list_movements` recebem `sku: SkuInPath`, e `list_movements` também `after: After = None`.
- `list_products` recebe `after: schemas.Sku | None = None`.

## Resultados esperados

Antes, três falhas do serviço e três vendas em que ninguém deveria confiar, no Linux com PostgreSQL 17 em Docker:

```text
13 digits: 500 Internal Server Error
a NUL in the code: 500 Internal Server Error
a NUL in the address: 500 Internal Server Error
an unknown field: 201 {"id":12,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":24}
a number between quotes: 201 {"id":13,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":23}
a body of 100 kB: 201 {"id":14,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":22}
```

Depois, com o serviço reiniciado, cada 422 cita o campo a corrigir:

```text
13 digits: 422 "errors":[{"field":"quantity","message":"Input should be less than or equal to 1000000"}]}
a NUL in the code: 422 ors":[{"field":"sku","message":"String should match pattern '^[A-Z0-9]+(-[A-Z0-9]+)*$'"}]}
a NUL in the address: 422 ors":[{"field":"sku","message":"String should match pattern '^[A-Z0-9]+(-[A-Z0-9]+)*$'"}]}
an unknown field: 422 ed in errors.","errors":[{"field":"discount","message":"Extra inputs are not permitted"}]}
a number between quotes: 422 d in errors.","errors":[{"field":"quantity","message":"Input should be a valid integer"}]}
a body of 100 kB: 413 -large","title":"The body is too large","status":413,"detail":"The limit is 16384 bytes."}
```

A suíte termina com `1 failed, 137 passed`. O que falha é `test_a_defect_of_the_service_says_nothing_about_itself`, e a próxima aula conserta. O histórico também mostra `"by":null` em cada movimentação: o campo veio com o arquivo copiado, e [Registrar quem fez](../who-did-it/README.pt-BR.md) o preenche.

## Erros comuns

Cortar um texto longo para caber: o cliente acredita que tudo foi salvo. Pôr o limite só na tela: a requisição não precisa da tela. Esperar sempre ler o 413: com um corpo de vários megabytes, a conexão pode fechar enquanto o cliente ainda envia, e ele vê um erro de rede.

## Segurança

Envie valores estranhos só para o seu próprio serviço. O erro cita o campo e a regra, nunca o valor enviado, porque esse valor pode ser uma senha no campo errado.

## Atividade guiada

1. Preveja o status e quem recusa (`limits.py`, `schemas.py`, `rules.py` ou o login) e depois tente com `call.py`: marina compra 0 lâmpadas; marina compra 2000000; marina acrescenta um produto com o `sku` em minúsculas; alguém sem login envia uma movimentação com `discount=5`.
2. Por que "pelo menos 1" fica em `rules.py`, se "no máximo 1000000" está em `schemas.py`?
3. Alguém escreve `Ana Souza, 555-0100` no `reference` de uma reserva. Algum limite impede? O que você faria?

Compare com a [resposta](../answers/README.pt-BR.md#limitar-o-que-entra). Apague `strange.py` e faça um commit.

## Resumo

Quebre primeiro e depois dê a cada entrada um tamanho, uma faixa, um conjunto de caracteres e uma lista de campos conhecidos. Recuse cedo e cite o que precisa ser corrigido.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Permissão em cada operação](../permission-on-each-operation/README.pt-BR.md) · [Próxima: Segredos do serviço](../secrets-of-the-service/README.pt-BR.md)
