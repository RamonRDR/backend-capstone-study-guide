# Logs que respondem perguntas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Seguir uma requisição pelos logs sem registrar dados pessoais nem segredos

## Pré-requisitos

[Prova em uma máquina limpa](../../m07/a-clean-machine/README.pt-BR.md), com o Stockhouse 0.6 em `my-stockhouse`, tudo em commits e todos os testes passando. Em cada terminal novo, defina o endereço do banco e `STOCKHOUSE_ENVIRONMENT=practice`, como no M07.

## Conceitos

Ana diz: "uma venda falhou hoje de manhã". Hoje o log responde com linhas como esta, onde o M05 encontrou um token:

```text
INFO:     127.0.0.1:34064 - "GET /products?token=my-secret-token HTTP/1.1" 401 Unauthorized
```

Ela não tem hora, não diz quem chamou e repete tudo o que veio no endereço. Diz de menos e demais ao mesmo tempo.

O log novo escreve uma linha de JSON para cada requisição, com quatro decisões:

- **Um número para cada requisição**, enviado também ao cliente no cabeçalho `X-Request-ID`. Ele liga a reclamação, a resposta e as linhas.
- **O serviço escolhe o número.** Um que vem de fora poderia se repetir ou levar alguma coisa para dentro do log.
- **A rota e não o endereço:** `/products/{sku}/balances`, sem os valores.
- **O `id` da pessoa e não o nome.** Quem pode ler a tabela `users` consegue encontrar a pessoa, então o log ainda precisa de proteção.

O custo: uma pergunta sobre um valor, como "qual era o produto?", não tem resposta no log.

## Exemplos

Copie os arquivos prontos. O `Dockerfile` novo só desliga o log do uvicorn:

```bash
cp ../backend-capstone-study-guide/stockhouse/1.0/app/logs.py app/
cp ../backend-capstone-study-guide/stockhouse/1.0/app/errors.py app/
cp ../backend-capstone-study-guide/stockhouse/1.0/tests/test_logs.py tests/
cp ../backend-capstone-study-guide/stockhouse/1.0/tests/test_layers.py tests/
cp ../backend-capstone-study-guide/stockhouse/1.0/tests/test_limits.py tests/
cp ../backend-capstone-study-guide/stockhouse/1.0/Dockerfile .
```

Em `app/logs.py`, encontre `# The pattern of the route`. Troque esse comentário e as quatro linhas abaixo dele, até `user=scope.get("user_id"))`, pela versão que a maioria das pessoas escreveria primeiro:

```python
            record(logging.INFO, "request", method=scope["method"], route=scope["path"], status=status)
```

Agora conecte em `app/main.py`. Acrescente `import logging`, importe `logs` ao lado de `__version__` e `unexpected` ao lado de `add_errors`. As quatro linhas novas são as que têm `logs.`:

```python
    settings = settings or load_settings()
    logs.configure()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.engine = build_engine(settings.database_url)
        logs.record(logging.INFO, "started", version=__version__, environment="practice" if settings.practice else "shop")
        yield
        app.state.engine.dispose()
        logs.record(logging.INFO, "stopped")

    app = FastAPI(title="Stockhouse", version=__version__, lifespan=lifespan)
    add_errors(app)
    app.add_middleware(BodyLimit)
    app.add_middleware(logs.RequestLog, defect=unexpected)  # the last one added is the first to receive a request
```

Execute `python -m pytest -q tests/test_logs.py`. Quatro testes falham, e cada um aponta algo que a primeira versão esqueceu: os valores do endereço, a pessoa, o nível de uma falha e o ruído das verificações de saúde. Escreva a versão final no lugar da sua linha:

```python
            # The pattern of the route, such as /products/{sku}. An unknown address has none, and is not copied here.
            route = getattr(scope.get("route"), "path", None)
            if status >= 400 or route not in QUIET:
                record(logging.ERROR if status >= 500 else logging.INFO, "request", method=scope["method"], route=route,
                       status=status, ms=round((time.perf_counter() - start) * 1000), user=scope.get("user_id"))
```

Um teste ainda falha, porque ninguém diz ao log quem chamou. Em `app/routes.py`, mude `someone`:

```python
def someone(request: Request, database: Database, token: Token) -> access.Person:
    person = access.person_of(database, token)
    request.scope["user_id"] = person.id  # for the log, which keeps the number and never the name
    return person
```

Em `call.py`, acrescente o número às duas linhas `return` de `send`, para vê-lo depois de cada resposta:

```python
            return response.status, response.read().decode(), response.headers["X-Request-ID"]
        # and in the except
        return error.code, error.read().decode(), error.headers["X-Request-ID"]
```

## Resultados esperados

A suíte inteira termina com `199 passed`, mais os seus próprios testes. Inicie o serviço sem o log do uvicorn e mande as nossas linhas para um arquivo fora do repositório. Se o container `api` do M07 estiver no ar, pare-o antes com `docker compose stop api`:

```bash
python -m uvicorn app.main:create_app --factory --no-access-log > ../service.log
```

No outro terminal, Ana tenta vender demais:

```bash
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=500
```

```text
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"25 units of LAMP-E27 are available in NORTH.","available":25} 9e29f7adcbafe2ef
```

Procure o seu número, no Bash e no PowerShell:

```bash
grep 9e29f7adcbafe2ef ../service.log
```

```powershell
Select-String 9e29f7adcbafe2ef ../service.log
```

```json
{"time": "2026-12-28T08:17:59.436+00:00", "level": "info", "event": "request", "request": "9e29f7adcbafe2ef", "method": "POST", "route": "/movements", "status": 409, "ms": 22, "user": 2}
```

Executado no Linux com PostgreSQL 17 no Docker. O usuário 2 é Ana. Uma recusa tem o nível `info`, porque o serviço funcionou. Em um container, as mesmas linhas vêm de `docker compose logs --no-log-prefix api`.

## Erros comuns

"A resposta não tem número": falta o middleware em `main.py`, ou um serviço antigo continua no ar. Registrar tudo "por garantia": a linha útil some, e um dia entra um segredo. Escrever 409 como erro: logo ninguém olha os erros. Acrescentar `RequestLog` antes de `BodyLimit`: as recusas do limite ficariam sem linha.

## Segurança

Senhas, tokens e o endereço do banco nunca vão para um log. A [lista da OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) tem mais exemplos. Deixe `service.log` fora do Git e apague-o quando terminar.

## Atividade guiada

1. Alguém pede mais campos na linha. Para cada um, decida sim ou não, com o motivo: o corpo da requisição, a `reference` de uma reserva, o `sku`, o nome de usuário, o `type` de uma recusa.
2. Usando só a linha acima, escreva o que você consegue dizer a Ana sobre a venda que falhou e o que não consegue. O banco saberia o resto? E em uma venda aceita?
3. Aceite por um momento o número do cliente, com a linha abaixo em `app/logs.py`. Reinicie o serviço e envie as duas requisições. O que uma busca por esse número encontra agora? Que teste percebe? Desfaça:

```python
        number = dict(scope["headers"]).get(b"x-request-id", b"").decode() or secrets.token_hex(8)
```

```bash
curl -H "X-Request-ID: 9f2c41d07be35a18" http://127.0.0.1:8000/products
curl -H "X-Request-ID: 9f2c41d07be35a18" http://127.0.0.1:8000/no-such-address
```

4. Acrescente este defeito à lista em `tools/defects.json`, depois de uma vírgula, e execute `python tools/judge.py "the log"`. Depois registre a decisão em `docs/decisions` e faça um commit:

```json
{"name": "the log repeats the address with its values", "file": "app/logs.py", "old": "route = getattr(scope.get(\"route\"), \"path\", None)", "new": "route = scope[\"path\"]"}
```

No PowerShell, escreva `curl.exe`. Compare com a [resposta](../answers/README.pt-BR.md#logs-que-respondem-perguntas). Para a ideia em geral, veja [request IDs e logs](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m06/observability/README.pt-BR.md).

## Resumo

Uma linha para cada requisição, com um número que o cliente também recebe. Escreva o que ajuda a encontrar uma falha, deixe os valores de fora e faça um teste procurar o que nunca pode aparecer.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Diagnosticar uma falha](../diagnosing-a-failure/README.pt-BR.md)
