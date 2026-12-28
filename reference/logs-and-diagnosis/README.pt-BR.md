# Logs e diagnóstico

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

O que olhar quando algo falha, de fora para dentro. Olhe primeiro e mude depois.

## Request line

Registra cada requisição em uma linha de JSON: quando, qual operação, qual resposta, quanto tempo e o número da pessoa.

**Sintaxe**

```json
{"time": "UTC", "level": "info", "event": "request", "request": "NUMBER", "method": "METHOD",
 "route": "PATTERN", "status": 200, "ms": 0, "user": 0}
```

**Exemplo**

```json
{"time": "2026-12-28T08:17:15.116+00:00", "level": "info", "event": "request", "request": "1a730b84d364f35f",
 "method": "POST", "route": "/movements", "status": 409, "ms": 8, "user": 2}
```

**Cuidado:** `route` é o padrão, como `/products/{sku}/balances`, e não o endereço. O produto consultado não está no log, de propósito.

**Aprenda:** [Logs que respondem perguntas](../../modules/m08/logs-that-answer-questions/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/logging.html#logging.Formatter.format)

## Search by request number

Encontra todas as linhas de uma requisição, com o número que o cliente recebeu em `X-Request-ID`.

**Sintaxe**

```bash
docker compose logs --no-log-prefix api | grep NUMBER            # Bash
docker compose logs --no-log-prefix api | Select-String NUMBER   # PowerShell
```

**Exemplo**

```text
(the two lines of one request, shortened)
{"level": "warning", "event": "database unavailable", "request": "39bc951450d07e34", "reason": "connection failed: ..."}
{"level": "error", "event": "request", "request": "39bc951450d07e34", "route": "/products", "status": 503}
```

**Cuidado:** Sem o número, pergunte o horário e a operação. O horário do log é UTC. Sem Docker, as linhas estão no terminal do serviço.

**Aprenda:** [Logs que respondem perguntas](../../modules/m08/logs-that-answer-questions/README.pt-BR.md) · [Documentação](https://docs.docker.com/reference/cli/docker/compose/logs/)

## docker compose ps --all

Mostra se cada parte está no ar, inclusive as que pararam. É a primeira coisa a olhar quando ninguém consegue conectar.

**Sintaxe**

```bash
docker compose ps --all
```

**Exemplo**

```text
(two columns)
SERVICE    STATUS
api        Up 2 seconds (healthy)
database   Up 7 seconds (healthy)
migrate    Exited (0) 3 seconds ago
```

**Cuidado:** `Exited (0)` está certo para `migrate`, que roda uma vez. Sem `--all`, uma parte que parou não aparece.

**Aprenda:** [Diagnosticar uma falha](../../modules/m08/diagnosing-a-failure/README.pt-BR.md) · [Documentação](https://docs.docker.com/reference/cli/docker/compose/ps/)

## RuntimeError at startup

O serviço para na hora quando uma configuração falta ou está errada. A mensagem diz o nome da variável e nunca mostra o valor.

**Sintaxe**

```text
RuntimeError: VARIABLE must be ...
```

**Exemplo**

```text
RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
```

**Cuidado:** A linha útil é a última do traceback. Uma variável definida em outro terminal não existe neste.

**Aprenda:** [Configuração por ambiente](../../modules/m07/configuration-per-environment/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/os.html#os.environ)

## database unavailable

O serviço está no ar e não consegue chegar ao PostgreSQL. O campo `reason` guarda o que a rede ou o PostgreSQL disse.

**Sintaxe**

```text
GET /ready gives 503 and {"status":"database unavailable"}
```

**Exemplo**

```json
{"level": "warning", "event": "database unavailable", "request": "39bc951450d07e34",
 "reason": "connection failed: connection to server at \"127.0.0.1\", port 5433 failed: Connection refused"}
```

**Cuidado:** Inicie o banco, não o serviço: ele reconecta sozinho. Se `reason` fala da senha, o endereço e o banco discordam.

**Aprenda:** [Diagnosticar uma falha](../../modules/m08/diagnosing-a-failure/README.pt-BR.md) · [Documentação](https://docs.sqlalchemy.org/en/21/core/pooling.html#disconnect-handling-pessimistic)

## database not migrated

O PostgreSQL responde, mas falta uma tabela ou uma coluna desta versão. O banco é mais antigo que o código.

**Sintaxe**

```bash
python -m alembic current
python -m alembic upgrade head
```

**Exemplo**

```text
GET /ready
503 {"status":"database not migrated"}

(after python -m alembic upgrade head)
200 {"status":"ready"}
```

**Cuidado:** Com o Compose, leia antes `docker compose logs migrate`. Confira também se o endereço é o do banco certo.

**Aprenda:** [Diagnosticar uma falha](../../modules/m08/diagnosing-a-failure/README.pt-BR.md) · [Documentação](https://alembic.sqlalchemy.org/en/latest/tutorial.html#getting-information)

## defect line

Explica um 500: o tipo do erro e as linhas do nosso código por onde ele passou, com o número da requisição.

**Sintaxe**

```json
{"level": "error", "event": "defect", "request": "NUMBER", "error": "TYPE", "where": "FILE:LINE"}
```

**Exemplo**

```json
{"time": "2026-12-28T08:18:55.685+00:00", "level": "error", "event": "defect",
 "request": "0f4018862dfbf368", "error": "RuntimeError", "where": "routes.py:104"}
```

**Cuidado:** A mensagem do erro não está ali, porque poderia levar os dados de alguém. Reproduza o defeito na prática para vê-la.

**Aprenda:** [Diagnosticar uma falha](../../modules/m08/diagnosing-a-failure/README.pt-BR.md) · [Documentação](https://docs.python.org/3/library/traceback.html#traceback.extract_tb)

## A number looks wrong

Consulta o histórico antes que alguém corrija o saldo. Como gerente, leia as movimentações do produto e depois procure discordâncias.

**Sintaxe**

```text
GET /products/{sku}/movements
python tools/sql.py queries/disagreements.sql
```

**Exemplo**

```json
{"items": [{"id": 9, "warehouse": "NORTH", "change": -1, "reason": "correction", "by": "marina"},
           {"id": 8, "warehouse": "NORTH", "change": -10, "reason": "sale", "by": "ana"}], "next": 8}
```

**Cuidado:** Se o histórico explica o número, conte a prateleira e registre uma correção. Se não explica, pare: é um defeito, e um `UPDATE` à mão o esconderia.

**Aprenda:** [Saldo e histórico](../../modules/m03/balance-and-history/README.pt-BR.md) · [Documentação](https://www.postgresql.org/docs/17/functions-comparison.html)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Comandos de container e pipeline](../container-and-pipeline-commands/README.pt-BR.md) · [Próxima: Listas de conferência da entrega](../delivery-checklists/README.pt-BR.md)
