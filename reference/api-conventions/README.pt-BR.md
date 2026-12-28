# Convenções da API

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

O que todo cliente do Stockhouse pode esperar da API. Tokens e respostas longas aparecem encurtados.

## GET /health

Diz que o processo está no ar e qual é a versão. Nunca pergunta nada ao banco.

**Sintaxe**

```http
GET /health
```

**Exemplo**

```http
HTTP/1.1 200 OK

{"status":"ok","version":"1.0.0"}
```

**Cuidado:** Um 200 aqui não significa que uma venda pode ser registrada. Com o banco parado, a resposta continua sendo 200.

**Aprenda:** [Executar o primeiro marco](../../modules/m00/running-the-first-milestone/README.pt-BR.md) · [Documentação](https://fastapi.tiangolo.com/tutorial/first-steps/)

## GET /ready

Diz se o serviço consegue trabalhar agora: o banco responde e tem as tabelas e colunas desta versão.

**Sintaxe**

```http
GET /ready
```

**Exemplo**

```http
HTTP/1.1 503 Service Unavailable

{"status":"database not migrated"}
```

**Cuidado:** Não reinicie o processo por causa de um 503 aqui. Quando o banco volta, `/ready` responde 200 sem ajuda.

**Aprenda:** [A primeira migração](../../modules/m03/first-migration/README.pt-BR.md) · [Documentação](https://fastapi.tiangolo.com/advanced/response-change-status-code/)

## Authorization: Bearer

Leva o token de `POST /login` em cada requisição. No Stockhouse, ele vale por uma hora.

**Sintaxe**

```http
Authorization: Bearer TOKEN
```

**Exemplo**

```http
GET /products
Authorization: Bearer RtuoGsQ5...

HTTP/1.1 200 OK
```

**Cuidado:** Nunca envie o token no endereço. Endereços ficam guardados em históricos e logs.

**Aprenda:** [Acrescentar login ao serviço](../../modules/m05/adding-login/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc6750.html#section-2.1)

## Idempotency-Key

Dá nome a uma requisição que o cliente pode enviar de novo. O estoque muda uma vez, e cada repetição recebe a primeira resposta.

**Sintaxe**

```http
Idempotency-Key: VALUE CHOSEN BY THE CLIENT
```

**Exemplo**

```http
POST /movements
Idempotency-Key: till-1-0042

HTTP/1.1 201 Created

{"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-10,"reason":"sale","balance":15}
```

**Cuidado:** Uma venda nova precisa de uma chave nova. A mesma chave com outro corpo recebe 422, `key-reused`. O cabeçalho ainda é um rascunho da IETF, então cada API define os próprios detalhes.

**Aprenda:** [Repetição segura](../../modules/m04/safe-retries/README.pt-BR.md) · [Documentação](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/)

## X-Request-ID

Dá um número a cada resposta, inclusive a uma recusa. O mesmo número está no log.

**Sintaxe**

```http
X-Request-ID: 16 HEXADECIMAL CHARACTERS
```

**Exemplo**

```http
HTTP/1.1 409 Conflict
X-Request-ID: 1a730b84d364f35f
```

**Cuidado:** O serviço sempre cria o número e ignora um que o cliente envie, porque ele poderia se repetir ou confundir o log.

**Aprenda:** [Logs que respondem perguntas](../../modules/m08/logs-that-answer-questions/README.pt-BR.md) · [Documentação](https://fastapi.tiangolo.com/tutorial/middleware/)

## after and next

Leem uma lista longa em páginas. Envie o valor de `next` como `after` e pare quando `next` for `null`.

**Sintaxe**

```http
GET /products?limit=NUMBER&after=NEXT
```

**Exemplo**

```http
GET /products/LAMP-E27/movements?limit=2

{"items":[{"id":9, ...}, {"id":8, ...}],"next":8}

GET /products/LAMP-E27/movements?limit=2&after=8
```

**Cuidado:** `next` é uma posição, não um número de página. `limit` vai de 1 a 100 e vale 50 quando falta.

**Aprenda:** [Listas e relatórios](../../modules/m04/lists-and-reports/README.pt-BR.md) · [Documentação](https://fastapi.tiangolo.com/tutorial/query-params/)

## 201 Created

Diz que um `POST` criou algo: um produto, uma movimentação, uma transferência ou uma reserva. O corpo traz o resultado.

**Sintaxe**

```python
@private.post("/RESOURCE", status_code=201, response_model=schemas.MODEL)
```

**Exemplo**

```http
POST /products

HTTP/1.1 201 Created

{"sku":"PLUG-3","name":"Plug"}
```

**Cuidado:** O FastAPI responde 200 quando você esquece `status_code`. Liberar e entregar respondem 200 de propósito, porque mudam uma reserva que já existe.

**Aprenda:** [A primeira fatia completa](../../modules/m04/first-complete-slice/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.2)

## application/problem+json

Dá o mesmo formato a toda recusa. O cliente decide por `type` e pode ler campos extras.

**Sintaxe**

```json
{"type": "/problems/NAME", "title": "TEXT", "status": 409, "detail": "TEXT"}
```

**Exemplo**

```json
{"type": "/problems/not-enough-units", "title": "Not enough units", "status": 409,
 "detail": "15 units of LAMP-E27 are available in NORTH.", "available": 15}
```

**Cuidado:** Os textos de `title` e `detail` são para pessoas e podem mudar. Um cliente que os compara vai quebrar.

**Aprenda:** [Um só formato de erro](../../modules/m02/one-error-format/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9457.html#section-3)

## GET /openapi.json

Descreve as operações, os campos e os status que a versão no ar oferece. A página `/docs` é feita a partir dele.

**Sintaxe**

```http
GET /openapi.json
```

**Exemplo**

```json
{"paths": {"/transfers": {"post": {"responses": {"201": {}, "401": {}, "404": {}, "409": {}, "422": {}, "503": {}}}}}}
```

**Cuidado:** O exemplo mostra só os status de uma operação. O FastAPI não vê uma recusa criada pelas suas regras, então declare em `responses`.

**Aprenda:** [Testar o contrato](../../modules/m06/testing-the-contract/README.pt-BR.md) · [Documentação](https://fastapi.tiangolo.com/tutorial/first-steps/)

## Compatible change

Acrescenta algo sem quebrar um cliente que já funciona. A partir da 1.0, uma mudança que quebra vai para um novo endereço, `/v2`.

**Sintaxe**

```text
Compatible: a new operation, a new optional field, a new field in an answer
Breaking:   something removed or renamed, a new required field, a lower limit
```

**Exemplo**

```text
Compatible: "note" is added to the answer of POST /movements
Breaking:   POST /transfers: the field driver is now required
```

**Cuidado:** Um novo significado para um campo antigo também quebra clientes, e nenhuma ferramenta percebe.

**Aprenda:** [Contrato e compatibilidade](../../modules/m02/contract-and-compatibility/README.pt-BR.md) · [Documentação](https://semver.org/)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Desenho e decisões](../design-and-decisions/README.pt-BR.md) · [Próxima: Erros e status codes](../errors-and-status-codes/README.pt-BR.md)
