# Convenciones de la API

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Lo que todo cliente de Stockhouse puede esperar de la API. Los tokens y las respuestas largas aparecen acortados.

## GET /health

Dice que el proceso está activo y cuál es la versión. Nunca pregunta nada a la base de datos.

**Sintaxis**

```http
GET /health
```

**Ejemplo**

```http
HTTP/1.1 200 OK

{"status":"ok","version":"1.0.0"}
```

**Cuidado:** Un 200 aquí no significa que se pueda registrar una venta. Con la base de datos detenida, la respuesta sigue siendo 200.

**Aprende:** [Ejecutar el primer hito](../../modules/m00/running-the-first-milestone/README.es.md) · [Documentación](https://fastapi.tiangolo.com/tutorial/first-steps/)

## GET /ready

Dice si el servicio puede trabajar ahora: la base de datos responde y tiene las tablas y columnas de esta versión.

**Sintaxis**

```http
GET /ready
```

**Ejemplo**

```http
HTTP/1.1 503 Service Unavailable

{"status":"database not migrated"}
```

**Cuidado:** No reinicies el proceso por un 503 aquí. Cuando la base de datos vuelve, `/ready` responde 200 sin ayuda.

**Aprende:** [La primera migración](../../modules/m03/first-migration/README.es.md) · [Documentación](https://fastapi.tiangolo.com/advanced/response-change-status-code/)

## Authorization: Bearer

Lleva el token de `POST /login` en cada petición. En Stockhouse, vale una hora.

**Sintaxis**

```http
Authorization: Bearer TOKEN
```

**Ejemplo**

```http
GET /products
Authorization: Bearer RtuoGsQ5...

HTTP/1.1 200 OK
```

**Cuidado:** Nunca envíes el token en la dirección. Las direcciones quedan guardadas en historiales y logs.

**Aprende:** [Añadir inicio de sesión al servicio](../../modules/m05/adding-login/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc6750.html#section-2.1)

## Idempotency-Key

Da nombre a una petición que el cliente puede enviar de nuevo. El stock cambia una vez, y cada repetición recibe la primera respuesta.

**Sintaxis**

```http
Idempotency-Key: VALUE CHOSEN BY THE CLIENT
```

**Ejemplo**

```http
POST /movements
Idempotency-Key: till-1-0042

HTTP/1.1 201 Created

{"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
```

**Cuidado:** Una venta nueva necesita una clave nueva. La misma clave con otro cuerpo recibe 422, `key-reused`. La cabecera todavía es un borrador de la IETF, así que cada API define sus propios detalles.

**Aprende:** [Reintentos seguros](../../modules/m04/safe-retries/README.es.md) · [Documentación](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/)

## X-Request-ID

Da un número a cada respuesta, también a un rechazo. El mismo número está en el log.

**Sintaxis**

```http
X-Request-ID: 16 HEXADECIMAL CHARACTERS
```

**Ejemplo**

```http
HTTP/1.1 409 Conflict
X-Request-ID: 1a730b84d364f35f
```

**Cuidado:** El servicio siempre crea el número e ignora uno que envíe el cliente, porque podría repetirse o confundir el log.

**Aprende:** [Logs que responden preguntas](../../modules/m08/logs-that-answer-questions/README.es.md) · [Documentación](https://fastapi.tiangolo.com/tutorial/middleware/)

## after and next

Leen una lista larga por páginas. Envía el valor de `next` como `after` y detente cuando `next` sea `null`.

**Sintaxis**

```http
GET /products?limit=NUMBER&after=NEXT
```

**Ejemplo**

```http
GET /products/LAMP-E27/movements?limit=2

{"items":[{"id":9, ...}, {"id":8, ...}],"next":8}

GET /products/LAMP-E27/movements?limit=2&after=8
```

**Cuidado:** `next` es una posición, no un número de página. `limit` va de 1 a 100 y vale 50 cuando falta.

**Aprende:** [Listas e informes](../../modules/m04/lists-and-reports/README.es.md) · [Documentación](https://fastapi.tiangolo.com/tutorial/query-params/)

## 201 Created

Dice que un `POST` creó algo: un producto, un movimiento, una transferencia o una reserva. El cuerpo trae el resultado.

**Sintaxis**

```python
@private.post("/RESOURCE", status_code=201, response_model=schemas.MODEL)
```

**Ejemplo**

```http
POST /products

HTTP/1.1 201 Created

{"sku":"PLUG-3","name":"Plug"}
```

**Cuidado:** FastAPI responde 200 cuando olvidas `status_code`. Liberar y entregar responden 200 a propósito, porque cambian una reserva que ya existe.

**Aprende:** [La primera porción completa](../../modules/m04/first-complete-slice/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.2)

## application/problem+json

Da el mismo formato a todos los rechazos. El cliente decide por `type` y puede leer campos adicionales.

**Sintaxis**

```json
{"type": "/problems/NAME", "title": "TEXT", "status": 409, "detail": "TEXT"}
```

**Ejemplo**

```json
{"type": "/problems/not-enough-units", "title": "Not enough units", "status": 409,
 "detail": "15 units of LAMP-E27 are available in NORTH.", "available": 15}
```

**Cuidado:** Los textos de `title` y `detail` son para personas y pueden cambiar. Un cliente que los compara se romperá.

**Aprende:** [Un solo formato de error](../../modules/m02/one-error-format/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9457.html#section-3)

## GET /openapi.json

Describe las operaciones, los campos y los códigos de estado que ofrece la versión activa. La página `/docs` se crea a partir de él.

**Sintaxis**

```http
GET /openapi.json
```

**Ejemplo**

```json
{"paths": {"/transfers": {"post": {"responses": {"201": {}, "401": {}, "404": {}, "409": {}, "422": {}, "503": {}}}}}}
```

**Cuidado:** El ejemplo muestra solo los códigos de una operación. FastAPI no ve un rechazo que crean tus reglas, así que decláralo en `responses`.

**Aprende:** [Probar el contrato](../../modules/m06/testing-the-contract/README.es.md) · [Documentación](https://fastapi.tiangolo.com/tutorial/first-steps/)

## Compatible change

Agrega algo sin romper un cliente que ya funciona. Desde la 1.0, un cambio que rompe va a una dirección nueva, `/v2`.

**Sintaxis**

```text
Compatible: a new operation, a new optional field, a new field in an answer
Breaking:   something removed or renamed, a new required field, a lower limit
```

**Ejemplo**

```text
Compatible: "note" is added to the answer of POST /movements
Breaking:   POST /transfers: the field driver is now required
```

**Cuidado:** Un nuevo significado para un campo antiguo también rompe clientes, y ninguna herramienta lo nota.

**Aprende:** [Contrato y compatibilidad](../../modules/m02/contract-and-compatibility/README.es.md) · [Documentación](https://semver.org/)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Diseño y decisiones](../design-and-decisions/README.es.md) · [Siguiente: Errores y códigos de estado](../errors-and-status-codes/README.es.md)
