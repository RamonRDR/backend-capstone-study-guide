# Logs y diagnóstico

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Qué mirar cuando algo falla, de afuera hacia adentro. Mira primero y cambia después.

## Request line

Registra cada petición en una línea de JSON: cuándo, qué operación, qué respuesta, cuánto tardó y el número de la persona.

**Sintaxis**

```json
{"time": "UTC", "level": "info", "event": "request", "request": "NUMBER", "method": "METHOD",
 "route": "PATTERN", "status": 200, "ms": 0, "user": 0}
```

**Ejemplo**

```json
{"time": "2026-12-28T08:17:15.116+00:00", "level": "info", "event": "request", "request": "1a730b84d364f35f",
 "method": "POST", "route": "/movements", "status": 409, "ms": 8, "user": 2}
```

**Cuidado:** `route` es el patrón, como `/products/{sku}/balances`, y no la dirección. El producto consultado no está en el log, a propósito.

**Aprende:** [Logs que responden preguntas](../../modules/m08/logs-that-answer-questions/README.es.md) · [Documentación](https://docs.python.org/3/library/logging.html#logging.Formatter.format)

## Search by request number

Encuentra todas las líneas de una petición, con el número que el cliente recibió en `X-Request-ID`.

**Sintaxis**

```bash
docker compose logs --no-log-prefix api | grep NUMBER            # Bash
docker compose logs --no-log-prefix api | Select-String NUMBER   # PowerShell
```

**Ejemplo**

```text
(the two lines of one request, shortened)
{"level": "warning", "event": "database unavailable", "request": "39bc951450d07e34", "reason": "connection failed: ..."}
{"level": "error", "event": "request", "request": "39bc951450d07e34", "route": "/products", "status": 503}
```

**Cuidado:** Sin el número, pregunta la hora y la operación. La hora del log es UTC. Sin Docker, las líneas están en el terminal del servicio.

**Aprende:** [Logs que responden preguntas](../../modules/m08/logs-that-answer-questions/README.es.md) · [Documentación](https://docs.docker.com/reference/cli/docker/compose/logs/)

## docker compose ps --all

Muestra si cada parte está activa, también las que se detuvieron. Es lo primero que se mira cuando nadie puede conectarse.

**Sintaxis**

```bash
docker compose ps --all
```

**Ejemplo**

```text
(two columns)
SERVICE    STATUS
api        Up 2 seconds (healthy)
database   Up 7 seconds (healthy)
migrate    Exited (0) 3 seconds ago
```

**Cuidado:** `Exited (0)` es correcto para `migrate`, que se ejecuta una vez. Sin `--all`, una parte que se detuvo no aparece.

**Aprende:** [Diagnosticar un fallo](../../modules/m08/diagnosing-a-failure/README.es.md) · [Documentación](https://docs.docker.com/reference/cli/docker/compose/ps/)

## RuntimeError at startup

El servicio se detiene de inmediato cuando una configuración falta o es incorrecta. El mensaje nombra la variable y nunca muestra su valor.

**Sintaxis**

```text
RuntimeError: VARIABLE must be ...
```

**Ejemplo**

```text
RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
```

**Cuidado:** La línea útil es la última del traceback. Una variable definida en otro terminal no existe en este.

**Aprende:** [Configuración por entorno](../../modules/m07/configuration-per-environment/README.es.md) · [Documentación](https://docs.python.org/3/library/os.html#os.environ)

## database unavailable

El servicio está activo y no puede llegar a PostgreSQL. El campo `reason` guarda lo que dijo la red o PostgreSQL.

**Sintaxis**

```text
GET /ready gives 503 and {"status":"database unavailable"}
```

**Ejemplo**

```json
{"level": "warning", "event": "database unavailable", "request": "39bc951450d07e34",
 "reason": "connection failed: connection to server at \"127.0.0.1\", port 5433 failed: Connection refused"}
```

**Cuidado:** Inicia la base de datos, no el servicio: se reconecta solo. Si `reason` habla de la contraseña, la dirección y la base de datos no coinciden.

**Aprende:** [Diagnosticar un fallo](../../modules/m08/diagnosing-a-failure/README.es.md) · [Documentación](https://docs.sqlalchemy.org/en/21/core/pooling.html#disconnect-handling-pessimistic)

## database not migrated

PostgreSQL responde, pero falta una tabla o una columna de esta versión. La base de datos es más antigua que el código.

**Sintaxis**

```bash
python -m alembic current
python -m alembic upgrade head
```

**Ejemplo**

```text
GET /ready
503 {"status":"database not migrated"}

(after python -m alembic upgrade head)
200 {"status":"ready"}
```

**Cuidado:** Con Compose, lee antes `docker compose logs migrate`. Comprueba también que la dirección sea la de la base de datos correcta.

**Aprende:** [Diagnosticar un fallo](../../modules/m08/diagnosing-a-failure/README.es.md) · [Documentación](https://alembic.sqlalchemy.org/en/latest/tutorial.html#getting-information)

## defect line

Explica un 500: el tipo del error y las líneas de nuestro código por donde pasó, con el número de la petición.

**Sintaxis**

```json
{"level": "error", "event": "defect", "request": "NUMBER", "error": "TYPE", "where": "FILE:LINE"}
```

**Ejemplo**

```json
{"time": "2026-12-28T08:18:55.685+00:00", "level": "error", "event": "defect",
 "request": "0f4018862dfbf368", "error": "RuntimeError", "where": "routes.py:104"}
```

**Cuidado:** El mensaje del error no está ahí, porque podría llevar los datos de alguien. Reproduce el defecto en la práctica para verlo.

**Aprende:** [Diagnosticar un fallo](../../modules/m08/diagnosing-a-failure/README.es.md) · [Documentación](https://docs.python.org/3/library/traceback.html#traceback.extract_tb)

## A number looks wrong

Consulta el historial antes de que alguien corrija el saldo. Como gerente, lee los movimientos del producto y después busca discrepancias.

**Sintaxis**

```text
GET /products/{sku}/movements
python tools/sql.py queries/disagreements.sql
```

**Ejemplo**

```json
{"items": [{"id": 9, "warehouse": "NORTH", "change": -1, "reason": "correction", "by": "marina"},
           {"id": 8, "warehouse": "NORTH", "change": -10, "reason": "sale", "by": "ana"}], "next": 8}
```

**Cuidado:** Si el historial explica el número, cuenta el estante y registra una corrección. Si no lo explica, detente: es un defecto, y un `UPDATE` a mano lo ocultaría.

**Aprende:** [Saldo e historial](../../modules/m03/balance-and-history/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/functions-comparison.html)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Comandos de contenedor y pipeline](../container-and-pipeline-commands/README.es.md) · [Siguiente: Listas de comprobación de la entrega](../delivery-checklists/README.es.md)
