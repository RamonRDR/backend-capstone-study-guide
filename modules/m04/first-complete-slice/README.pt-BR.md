# A primeira fatia completa

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Entregar uma operação da rota à tabela, com o teste dela

## Pré-requisitos

[Mudar uma tabela em uso](../../m03/changing-a-table-in-use/README.pt-BR.md), com o seu Stockhouse no marco 0.2, os dados de exemplo carregados e todos os testes passando.

## Conceitos

Compare o R1, "registrar produtos e depósitos", com as operações do seu `docs/api.md`. Nenhuma operação faz isso. Até hoje, um produto só entrava por `python -m app.seed`. A revisão no papel do M02 não viu o buraco, porque nenhuma história começava com um produto que ainda não existe.

Isso também é uma boa primeira fatia: uma operação, da requisição à tabela, com o teste dela. Ela tem pouca regra de negócio, então dá para olhar o caminho que todas as outras operações vão seguir:

| Arquivo | A parte dele em `POST /products` |
|---|---|
| `schemas.py` | Diz como é um corpo válido |
| `routes.py` | Recebe a requisição e chama uma função |
| `catalog.py` | Grava a linha em uma transação, ou recusa |
| `rules.py` | Guarda os nomes das recusas |
| `errors.py` | Transforma cada recusa no formato de erro do M02 |

Como recusar um `sku` repetido? Perguntar "já existe?" e depois inserir deixa um intervalo entre os dois passos. Em vez disso, insira direto e deixe a restrição de unicidade decidir: com `ON CONFLICT DO NOTHING`, se nenhuma linha volta, o produto já estava lá.

## Exemplos

Copie os arquivos prontos. A migração, os modelos e os schemas já trazem as transferências, as reservas e as requisições repetidas das próximas aulas:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.3/migrations/versions/0003_transfers_and_reservations.py migrations/versions/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/models.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/schemas.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/errors.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/app/rules.py app/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/conftest.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_database.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.3/tests/test_service.py tests/
python -m alembic upgrade head
```

Em `app/rules.py`, apague tudo a partir de `def check_units` até o fim. Você vai escrever essa parte na próxima aula, e hoje ficam só as recusas. Depois escreva o teste primeiro, em `tests/test_catalog.py`. A fixture `shop` é o serviço com os dados de exemplo:

```python
import pytest


def test_a_new_product(shop):
    body = {"sku": "PLUG-3", "name": "Plug, 3 pins"}
    response = shop.post("/products", json=body)
    assert (response.status_code, response.json()) == (201, body)


@pytest.mark.parametrize(("path", "body"), [("/products", {"sku": "LAMP-E27", "name": "Again"})])
def test_a_code_never_repeats(shop, path, body):
    response = shop.post(path, json=body)
    assert (response.status_code, response.json()["type"]) == (409, "/problems/already-exists")


@pytest.mark.parametrize("body", [{"sku": "lamp e27", "name": "Lamp"}, {"sku": "LAMP-1", "name": ""}, {"sku": "LAMP-1"}])
def test_a_wrong_product(shop, body):
    response = shop.post("/products", json=body)
    assert (response.status_code, response.json()["type"]) == (422, "/problems/invalid-request")
```

Execute `python -m pytest -q`. Os cinco casos novos falham, porque o endereço não existe. Agora suba a partir da tabela. Em `app/database.py`, importe `Iterator` de `collections.abc`, `contextmanager` de `contextlib`, `Session` de `sqlalchemy.orm` e também `InterfaceError` e `OperationalError` ao lado dos outros erros. Depois acrescente, abaixo de `READY` e abaixo de `build_engine`:

```python
class Unavailable(Exception):
    """PostgreSQL did not answer, or gave up. Nothing was changed, and trying again later may work."""


@contextmanager
def transaction(engine: Engine) -> Iterator[Session]:
    """Everything inside happens, or nothing does. An exception undoes it."""
    try:
        with Session(engine) as session, session.begin():
            yield session
    except (OperationalError, InterfaceError) as error:
        raise Unavailable from error
```

Crie `app/catalog.py`:

```python
"""Products and warehouses: record them, find them and list them."""
from sqlalchemy import Engine
from sqlalchemy.dialects.postgresql import insert

from app.database import transaction
from app.models import Product
from app.rules import AlreadyExists


def add_product(engine: Engine, sku: str, name: str) -> dict:
    with transaction(engine) as session:
        # Asking first and inserting later would let two equal requests pass together.
        new = insert(Product).values(sku=sku, name=name).on_conflict_do_nothing(index_elements=["sku"])
        if session.scalar(new.returning(Product.id)) is None:
            raise AlreadyExists(f"There is already a product {sku}.")
    return {"sku": sku, "name": name}
```

E `app/routes.py`:

```python
"""The operations of docs/api.md. A route reads the request, calls one function and gives its answer."""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request

from app import catalog, schemas


def engine_of(request: Request) -> Any:
    return request.app.state.engine


Database = Annotated[Any, Depends(engine_of)]
router = APIRouter()


@router.post("/products", status_code=201, response_model=schemas.Product)
def add_product(body: schemas.Product, database: Database) -> dict:
    return catalog.add_product(database, **body.model_dump())
```

Em `app/main.py`, importe `add_errors` de `app.errors` e `router` de `app.routes` e ligue os dois logo depois da linha `app = FastAPI(...)`. Copie também do marco a primeira linha do arquivo, a descrição do 0.3:

```python
    add_errors(app)
    app.include_router(router)
```

## Resultados esperados

O final da primeira execução e da última:

```text
5 failed, 32 passed in 3.60s
37 passed in 3.71s
```

Inicie o serviço e abra `http://127.0.0.1:8000/docs`. Essa página envia requisições sem outra ferramenta. Envie o mesmo produto duas vezes, e a segunda resposta é uma recusa que você não escreveu na rota:

```json
{"type":"/problems/already-exists","title":"It already exists","status":409,"detail":"There is already a product PLUG-3."}
```

Um endereço que não existe agora também responde no mesmo formato. Isto foi executado no Linux com PostgreSQL 17 em Docker. Reinicie o serviço depois de cada mudança no código neste módulo.

## Erros comuns

"relation reservations does not exist", ou `/ready` com 503: a migração 0003 não foi aplicada. Todos os testes novos com 404: o router não foi ligado em `main.py`. "cannot import name": `rules.py` perdeu uma das seis recusas. Fazer todas as tabelas, depois todas as regras e depois todas as rotas: por semanas não há nada para mostrar.

## Segurança

Os valores do corpo vão para o PostgreSQL como parâmetros do `insert`, nunca dentro do texto do SQL. Por enquanto, qualquer um que alcance o serviço pode acrescentar um produto. Ele escuta só na sua máquina, e o M05 decide quem pode fazer isso.

## Atividade guiada

1. Entregue `POST /warehouses` do mesmo jeito: um teste para um depósito novo e um para um código repetido, os dois falhando antes, e depois a função e a rota. O corpo tem `code` e `name`.
2. Uma pessoa da equipe prefere um `SELECT` antes, um `INSERT` só quando nada foi encontrado, e a mesma recusa. Os seus testes percebem a diferença? O que recebe a segunda de duas requisições iguais que chegam juntas?
3. Acrescente as duas operações ao `docs/api.md`, com uma frase que diga por que chegaram tarde.

Compare com a [resposta](../answers/README.pt-BR.md#a-primeira-fatia-completa).

## Resumo

A primeira fatia atravessa todas as camadas e faz uma coisa pequena. Teste primeiro, deixe a restrição decidir o que é repetido e levante uma recusa que outro arquivo traduz.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Regras de negócio em um só lugar](../business-rules-in-one-place/README.pt-BR.md)
