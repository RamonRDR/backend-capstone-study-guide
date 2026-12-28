# Segredos do serviço

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Manter os segredos do serviço fora do código, dos logs e dos erros

## Pré-requisitos

[Limitar o que entra](../limiting-input/README.pt-BR.md), com um teste falhando: o que trata de um defeito do serviço. Para saber mais sobre o assunto, veja [segredos e proteção](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/secrets-and-hardening/README.pt-BR.md).

## Conceitos

O Stockhouse tem três segredos: o endereço do banco, que leva uma senha; as senhas das pessoas; e os tokens. Você não escreveu nenhum deles no código. Eles vazam de outros jeitos: uma linha que alguém pôs para entender um problema, um erro que mostra demais, um comando que o terminal lembra.

Então a pergunta não é "onde eu guardo?", e sim "onde isso poderia aparecer?":

| Lugar | O que impede no Stockhouse |
|---|---|
| As configurações, quando mostradas | `repr=False` em `app/settings.py` |
| O banco, quando copiado | Só hashes de senhas e tokens |
| O endereço de uma requisição, que o servidor escreve no log | O token vai no cabeçalho |
| Uma resposta de erro | Um só formato, sem o valor enviado |
| O log do serviço | Nenhuma linha escreve um corpo, e um teste procura os segredos |
| O histórico do terminal | `app/users.py` pede a senha e nunca a recebe como argumento |
| Git | Leia `git status` e procure antes de cada commit |

Um erro inesperado tem dois leitores. Quem conserta o serviço precisa dos detalhes, então eles vão para o log. O cliente não pode fazer nada com eles, então recebe só que o serviço falhou.

## Exemplos

Em `app/errors.py`, acrescente a função e registre-a no fim de `add_errors`:

```python
def unexpected(request: Request, error: Exception) -> JSONResponse:
    """A defect of the service. The server writes the details in its log, and the client receives none of them."""
    return problem("internal", 500, "The service failed", "The failure was recorded. Trying again may not help.")


# At the end of add_errors:
    app.add_exception_handler(Exception, unexpected)
```

Agora o teste que procura os segredos. Em `tests/test_access.py`, acrescente os imports no topo e os dois testes no final:

```python
import logging

from sqlalchemy import select

from app.models import Token, User


def test_no_secret_is_kept_or_logged(session, shop, caplog):
    caplog.set_level(logging.DEBUG)
    token = log_in(shop).json()["token"]
    log_in(shop, password="a-wrong-secret")
    kept = str(session.execute(select(User.password)).all()) + str(session.execute(select(Token.hash)).all())
    for secret in (token, "practice-only", "a-wrong-secret"):
        assert secret not in kept and secret not in caplog.text


def test_a_wrong_body_does_not_come_back(shop):
    response = shop.post("/login", json={"username": "ana", "password": "practice-only", "pin": "4711"})
    assert response.status_code == 422 and response.json()["errors"][0]["field"] == "pin"
    assert "4711" not in response.text and "practice-only" not in response.text
```

Rode os testes, reinicie o serviço e olhe alguns dos lugares. No PowerShell, escreva `curl.exe`:

```bash
python -m pytest -q
python -c "from app.settings import load_settings; from app.database import build_engine; s = load_settings(); print(s); print(build_engine(s.database_url).url)"
curl "http://127.0.0.1:8000/products?token=my-secret-token"
git grep -n practice-only
git log --oneline -S practice-only
```

## Resultados esperados

Os testes terminam com `140 passed`. As configurações e o endereço escondem a senha. Isto foi executado no Linux com PostgreSQL 17 em Docker:

```text
Settings()
postgresql+psycopg://stockhouse:***@127.0.0.1:5433/stockhouse
```

A requisição com o token no endereço recebe 401. Mas olhe o terminal do serviço. O token está lá, e logs são copiados, enviados e guardados por meses:

```text
INFO:     127.0.0.1:41746 - "GET /products?token=my-secret-token HTTP/1.1" 401 Unauthorized
```

`git grep` acha a senha pública em `compose.yaml`, `call.py`, `app/seed.py` e nos testes, e `git log -S` acha os commits que a trouxeram ou tiraram. Aqui isso é esperado. Com uma senha de verdade, cada linha seria um problema.

## Erros comuns

Apagar um segredo em um commit novo: o commit antigo ainda o tem. Troque o segredo primeiro e depois limpe. Esconder o erro também do log: o cliente está protegido, e ninguém consegue consertar o serviço. Escrever só "Internal Server Error" como texto: um cliente que lê JSON quebra no pior momento.

## Segurança

O comando que define `STOCKHOUSE_DATABASE_URL` fica no histórico do seu terminal. Com a senha pública, não faz mal. Com uma de verdade, carregue de um arquivo fora do repositório que só você possa ler, ou do lugar onde a equipe guarda segredos.

## Atividade guiada

Faça um commit. Depois plante cada vazamento sozinho, preveja se um teste o encontra, rode os testes e desfaça:

1. Em `login` de `app/routes.py`, antes do `return`: `__import__("logging").getLogger("stockhouse").info("login: %s", body)`.
2. Em `invalid` de `app/errors.py`, `"value": one["input"]` ao lado de `"message"`.
3. No mesmo lugar do item 1: `print("login:", body)`.

Um deles passa por todos os testes. Escreva o teste que o encontra, em um arquivo novo, `tests/test_secrets.py`. O último vazamento é real, e ninguém o plantou. Execute o comando abaixo, digite uma senha qualquer com 12 caracteres ou mais e leia o fim do erro. O que aparece ali, e que argumento de `create_engine` esconde isso?

```bash
python -m app.users add aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa seller
```

Compare com a [resposta](../answers/README.pt-BR.md#segredos-do-serviço).

## Resumo

Pergunte onde um segredo poderia aparecer e procure ali com um teste. O log recebe os detalhes, o cliente recebe uma recusa curta, e nenhum dos dois recebe uma senha.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Limitar o que entra](../limiting-input/README.pt-BR.md) · [Próxima: Registrar quem fez](../who-did-it/README.pt-BR.md)
