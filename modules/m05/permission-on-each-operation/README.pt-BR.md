# Permissão em cada operação

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Proteger cada operação por papel e provar que uma rota nova não fica aberta

## Pré-requisitos

[Acrescentar login ao serviço](../adding-login/README.pt-BR.md), com o login funcionando e a sua mudança desfeita. Para revisar papéis, veja [escopos e papéis](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/scopes-and-roles/README.pt-BR.md).

## Conceitos

Você protegeu `/logout` escrevendo `dependencies=[Depends(someone)]` na rota. Daria para repetir isso em outras 11 rotas. O perigo é a próxima, que alguém escreve com pressa. Quando a proteção precisa ser lembrada, esquecer deixa uma porta aberta, e nada parece quebrado.

Então inverta o padrão. Um router, `private`, pede um token em toda rota. Outro, `public`, guarda as poucas que são abertas de propósito. Para abrir algo, agora alguém precisa escrever a palavra `public`. Depois, um teste lê o contrato e tenta cada operação sem token.

Duas recusas são diferentes para o cliente:

- **401:** o serviço não sabe quem você é. Faça login e tente de novo.
- **403:** ele sabe quem você é, e a resposta é não. Fazer login de novo não muda nada.

Onde fica cada regra? "Só gerentes acrescentam produtos" vale para a rota inteira, então a rota declara. "Só gerentes corrigem" depende do `reason` no corpo, então é uma regra de negócio e vai para `app/rules.py`.

## Exemplos

Comece pelos testes. No topo de `tests/test_access.py`, acrescente o import e a lista. Ponha os dois testes no final:

```python
import re

OPEN_ON_PURPOSE = {("GET", "/health"), ("GET", "/ready"), ("POST", "/login")}


def test_no_operation_is_open_by_accident(client):
    """It reads the list from the contract, so a route that someone adds tomorrow is also tried."""
    closed = 0
    for path, methods in client.get("/openapi.json").json()["paths"].items():
        for method in methods:
            if (method.upper(), path) in OPEN_ON_PURPOSE:
                continue
            for headers in ({}, {"Authorization": "Bearer wrong"}):
                response = client.request(method, re.sub(r"{\w+}", "1", path), headers=headers)
                assert response.status_code == 401, (method, path)
            closed += 1
    assert closed == 12


def test_only_a_manager_corrects(shop, as_seller):
    correction = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "correction", "quantity": -1}
    assert shop.post("/movements", json=correction, headers=as_seller).status_code == 403
    assert shop.post("/movements", json=correction).status_code == 201
```

Execute e veja os dois falharem. Depois, em `app/rules.py`, escreva a regra:

```python
def check_manager(role: str) -> None:
    if role != MANAGER:
        raise NotAllowed("Only a manager may do this.")


def check_reason(role: str, reason: str) -> None:
    """Sellers buy and sell. A correction changes the number without a customer or a supplier."""
    if reason == CORRECTION:
        check_manager(role)
```

Em `app/stock.py`, importe `Person` de `app.access`. Só o começo de `record_movement` muda:

```python
def record_movement(engine: Engine, person: Person, sku: str, warehouse: str, reason: str, quantity: int,
                    key: str | None = None) -> dict:
    rules.check_reason(person.role, reason)
```

Em `app/routes.py`, apague `router = APIRouter()` e ponha isto depois da função `someone`:

```python
Someone = Annotated[access.Person, Depends(someone)]


def only_a_manager(person: Someone) -> None:
    rules.check_manager(person.role)


MANAGERS = [Depends(only_a_manager)]
public = APIRouter()
# Every route of this router asks for a token, also the one that someone adds tomorrow.
private = APIRouter(dependencies=[Depends(someone)], responses=refusals(401))
```

Troque todo `@router.` por `@private.` e depois `@private.post("/login"` por `@public.post("/login"`. Estas rotas mudam mais:

```python
@private.post("/logout", status_code=204)

# add_product, and the same two changes in add_warehouse
@private.post("/products", status_code=201, response_model=schemas.Product, responses=refusals(403, 409, 422),
              dependencies=MANAGERS)

@private.post("/movements", status_code=201, response_model=schemas.RecordedMovement,
              responses=refusals(403, 404, 409, 422))
def record_movement(body: schemas.NewMovement, database: Database, person: Someone, key: Key = None) -> dict:
    return stock.record_movement(database, person, **body.model_dump(), key=key)
```

Em `app/main.py`, importe `private` e `public` no lugar de `router` e inclua os dois. Copie os testes das regras, rode tudo, reinicie e experimente:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_rules.py tests/test_rules.py
python -m pytest -q
python call.py nobody GET /products
python call.py ana GET "/products?limit=1"
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-1
python call.py marina POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-1
python call.py marina POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=1
```

## Resultados esperados

Um teste antigo falha: `test_without_the_database_the_refusal_has_the_same_format` esperava 503 e recebeu 401. Ele não envia token, então agora ninguém pergunta ao banco. O comportamento novo está certo. Nesse teste, acrescente `headers={"Authorization": "Bearer any"}` à requisição, e o resultado é `115 passed`. As requisições, no Linux com PostgreSQL 17 em Docker:

```text
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"Log in first, and send the token."}
200 {"items":[{"sku":"CABLE-10","name":"Cable, 10 metres","quantity":65,"available":65}],"next":"CABLE-10"}
403 {"type":"/problems/not-allowed","title":"Not allowed","status":403,"detail":"Only a manager may do this."}
201 {"id":10,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"correction","balance":24}
201 {"id":11,"sku":"LAMP-E27","warehouse":"NORTH","change":1,"reason":"correction","balance":25}
```

## Erros comuns

Responder 403 a quem não tem token: o cliente não descobre que um login ajudaria. Trocar o 503 do teste antigo por 401 só para ele passar: aí nada mais testa o banco fora do ar. Ler o papel do corpo ou de um cabeçalho do cliente: quem quer corrigir escreve `manager`.

## Segurança

O papel é lido do banco em cada requisição, então uma pessoa desativada perde o acesso na hora. Isso custa uma consulta curta, e é o motivo da escolha da aula anterior.

## Atividade guiada

Faça um commit. Depois, uma pessoa da equipe acrescenta um relatório rápido no fim de `app/routes.py`:

```python
@public.get("/sold")
def sold(database: Database) -> dict:
    return {"sold": 32}
```

1. Preveja o que `python -m pytest -q tests/test_access.py` diz e execute.
2. Troque `public` por `private`. O teste fica satisfeito? O que ele pede a você agora?
3. Volte para `public` e escreva `include_in_schema=False` na rota. Preveja e execute. Depois escreva um teste pequeno que feche esse buraco.

No final, remova a rota `/sold` e compare com a [resposta](../answers/README.pt-BR.md#permissão-em-cada-operação).

## Resumo

Fechado por padrão, aberto de propósito, e um teste que pergunta ao próprio contrato. A rota decide pelo papel, e as regras decidem quando a resposta depende do corpo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Acrescentar login ao serviço](../adding-login/README.pt-BR.md) · [Próxima: Limitar o que entra](../limiting-input/README.pt-BR.md)
