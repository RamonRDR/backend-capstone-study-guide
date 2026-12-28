# Acrescentar login ao serviço

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Acrescentar login com senhas em hash e tokens curtos sem mudar as regras de negócio

## Pré-requisitos

[Quem pode fazer o quê](../who-may-do-what/README.pt-BR.md), com `docs/roles.md` e `call.py` em `my-stockhouse`, e tudo em commits. Para revisar como tokens funcionam, veja [tokens](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/tokens/README.pt-BR.md).

## Conceitos

O serviço já funciona, e os 108 testes do marco 0.3 dizem isso. O login precisa chegar ao lado das regras do estoque, não dentro delas. Dá para provar de um jeito simples: `app/stock.py` e `app/catalog.py` não mudam nesta aula, e os testes antigos continuam passando.

Duas escolhas precisam de um motivo que seja deste projeto:

- **A senha** é guardada com scrypt, que vem com o Python. Argon2id é a primeira escolha do [guia da OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), mas seria mais uma dependência para atualizar. O mesmo guia aceita scrypt com 16 MiB, 8 e 5.
- **O token** é um valor aleatório, válido por uma hora, e a tabela guarda só o hash dele. Um token assinado pouparia uma consulta por requisição, mas continua válido até expirar e precisa de uma chave de assinatura para proteger. Quem sai da loja deve perder o acesso no mesmo dia, e só existe um serviço.

A recusa também é uma decisão. "Este usuário não existe" ajudaria alguém a juntar nomes. Então um usuário errado e uma senha errada recebem a mesma resposta, depois do mesmo trabalho.

## Exemplos

Copie as partes prontas. A migração e os modelos também trazem as colunas de quem fez cada mudança, que esperam vazias até [Registrar quem fez](../who-did-it/README.pt-BR.md):

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/migrations/versions/0004_users_and_authors.py migrations/versions/0004_users_and_authors.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/models.py app/models.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/access.py app/access.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/users.py app/users.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/seed.py app/seed.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/conftest.py tests/conftest.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_database.py tests/test_database.py
```

Leia `app/access.py`. Esta é a função de que a aula trata:

```python
def login(engine: Engine, username: str, password: str) -> dict:
    """Give a token, or one refusal that does not say which part was wrong."""
    with transaction(engine) as session:
        user = session.execute(select(User.id, User.password, User.role).where(User.username == username, User.active)).one_or_none()
    # Outside the transaction, because this is slow on purpose and must not hold a connection.
    saved = user.password if user else NOBODY
    correct = hmac.compare_digest(hash_password(password, saved.partition("$")[0]), saved)
    if user is None or not correct:
        raise NotAuthenticated("The user or the password is wrong.")
    with transaction(engine) as session:
        session.execute(delete(Token).where(Token.expires_at < func.now()))
        token = new_token(session, user.id)
    return {"token": token, "expires_in": int(LIFE.total_seconds()), "role": user.role}
```

Agora conecte. Em `app/rules.py`, acrescente os papéis e duas recusas, junto das linhas parecidas:

```python
SELLER, MANAGER = "seller", "manager"


class NotAuthenticated(Refusal):
    pass


class NotAllowed(Refusal):
    pass
```

Em `app/errors.py`, acrescente duas linhas a `PROBLEMS` e mude `refused`. Um 401 precisa dizer como se autenticar:

```python
# In PROBLEMS:
    rules.NotAuthenticated: ("not-authenticated", 401, "Log in first"),
    rules.NotAllowed: ("not-allowed", 403, "Not allowed"),


def refused(request: Request, error: rules.Refusal) -> JSONResponse:
    response = problem(*PROBLEMS[type(error)], error.detail, **error.extra)
    if response.status_code == 401:
        response.headers["WWW-Authenticate"] = "Bearer"
    return response
```

Acrescente estas duas classes a `app/schemas.py`:

```python
class Login(BaseModel):
    username: str
    password: str


class LoggedIn(BaseModel):
    token: str
    expires_in: Annotated[int, Field(description="In seconds.")]
    role: Literal["seller", "manager"]
```

Em `app/routes.py`, importe `access` de `app` e `HTTPBearer` de `fastapi.security`. Depois acrescente duas linhas a `DESCRIPTIONS` e o resto após `router = APIRouter()`:

```python
# In DESCRIPTIONS:
    401: "The token is missing, wrong or old",
    403: "This person may not do it",


# After router = APIRouter():
bearer = HTTPBearer(auto_error=False, description="The token of POST /login.")


def token_of(sent: Annotated[Any, Depends(bearer)]) -> str | None:
    return sent.credentials if sent else None


Token = Annotated[str | None, Depends(token_of)]


def someone(database: Database, token: Token) -> access.Person:
    return access.person_of(database, token)


@router.post("/login", response_model=schemas.LoggedIn, responses=refusals(401, 422))
def login(body: schemas.Login, database: Database) -> dict:
    return access.login(database, **body.model_dump())


@router.post("/logout", status_code=204, responses=refusals(401), dependencies=[Depends(someone)])
def logout(database: Database, token: Token) -> None:
    access.logout(database, token)
```

Em `FORBIDDEN` de `tests/test_layers.py`, acrescente `"access.py": WEB,` e `"users.py": WEB,`. Depois crie `tests/test_access.py`:

```python
def log_in(client, username="ana", password="practice-only"):
    return client.post("/login", json={"username": username, "password": password})


def test_a_wrong_user_and_a_wrong_password_look_the_same(shop):
    wrong = [log_in(shop, password="practice"), log_in(shop, username="nobody")]
    assert [one.status_code for one in wrong] == [401, 401]
    assert wrong[0].json() == wrong[1].json()


def test_a_token_works_until_the_logout(shop):
    headers = {"Authorization": "Bearer " + log_in(shop).json()["token"]}
    assert shop.post("/logout", headers=headers).status_code == 204
    assert shop.post("/logout", headers=headers).status_code == 401
```

Migre, carregue as pessoas de exemplo e rode os testes. Depois reinicie o serviço e faça login:

```bash
python -m alembic upgrade head
python -m app.seed
python -m pytest -q
git diff --stat -- app/stock.py app/catalog.py
python call.py nobody POST /login username=ana password=practice-only
python call.py nobody POST /login username=ana password=wrong
python call.py nobody POST /login username=nobody password=wrong
python tools/sql.py "SELECT username, role, left(password, 30) AS password FROM users"
```

## Resultados esperados

Os testes terminam com `112 passed`, ou alguns a mais se você manteve testes seus do M04, e o `git diff` não mostra nada: as regras não se mexeram. Executado no Linux com PostgreSQL 17 em Docker:

```text
200 {"token":"Ux2kYvfGkcqKZT4xObJjku38fCFmVR7_BhPql_Mv-L8","expires_in":3600,"role":"seller"}
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"The user or the password is wrong."}
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"The user or the password is wrong."}
username  role     password
marina    manager  stockhouse-sample$2898b7843599
ana       seller   stockhouse-sample$2898b7843599
(2 rows)
```

As duas pessoas de exemplo mostram o mesmo salt porque `app/seed.py` guarda um hash fixo. Uma pessoa de verdade recebe um salt novo. As outras operações continuam abertas: a próxima aula fecha todas.

## Erros comuns

"database not migrated" em `/ready`: os modelos novos precisam da migração 0004. A senha certa de `ana` é recusada: rode `python -m app.seed` de novo, porque as pessoas são novas nesse arquivo. Fazer login em cada teste: cada verificação é lenta de propósito, então o `conftest.py` cria o token direto.

## Segurança

A senha `practice-only` é pública, então `marina` e `ana` existem só para praticar. Uma senha na linha de comando fica no histórico do terminal. Faça isso só com esta. Para uma pessoa de verdade, `python -m app.users add bruno seller` pede a senha sem mostrá-la.

## Atividade guiada

As duas recusas têm o mesmo texto. Elas levam o mesmo tempo? Salve isto como `timing.py`:

```python
"""How long does the login take to refuse? The best of five, in milliseconds."""
import time

from call import send


def best(username):
    times = []
    for _ in range(5):
        start = time.perf_counter()
        send("POST", "/login", {"username": username, "password": "wrong"})
        times.append(time.perf_counter() - start)
    return round(min(times) * 1000)


print("ana:", best("ana"), "ms, nobody:", best("nobody"), "ms")
```

1. Execute e anote os dois números.
2. Uma pessoa da equipe acha estranha a linha com `NOBODY` e simplifica: logo depois da primeira consulta, `if user is None:` levanta a mesma recusa. Preveja os números novos e o resultado dos testes. Faça a mudança, reinicie, meça e desfaça.
3. Escreva `docs/decisions/0006-passwords-with-scrypt-and-tokens-in-the-database.md` com as suas palavras e acrescente à lista. Inclua uma situação que faria você escolher tokens assinados.

Compare com a [resposta](../answers/README.pt-BR.md#acrescentar-login-ao-serviço). Apague `timing.py` e faça um commit.

## Resumo

O login chegou ao lado das regras, e os testes antigos provam isso. Usuário errado e senha errada parecem iguais no texto e no tempo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Quem pode fazer o quê](../who-may-do-what/README.pt-BR.md) · [Próxima: Permissão em cada operação](../permission-on-each-operation/README.pt-BR.md)
