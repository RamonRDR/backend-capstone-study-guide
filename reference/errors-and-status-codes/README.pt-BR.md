# Erros e status codes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

As recusas do Stockhouse: quando cada uma aparece e o que o cliente pode fazer. Os corpos aparecem encurtados.

## 401 Unauthorized

O serviço não sabe quem está chamando: o token falta, está errado ou venceu, ou o login falhou. Faça login de novo.

**Sintaxe**

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer
```

**Exemplo**

```json
{"type": "/problems/not-authenticated", "status": 401, "detail": "Log in first, and send the token."}
```

**Cuidado:** Não diga se o erro foi no usuário ou na senha. A resposta contaria a uma pessoa de fora quais usuários existem.

**Aprenda:** [Acrescentar login ao serviço](../../modules/m05/adding-login/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.2)

## 403 Forbidden

O serviço sabe quem está chamando, e essa pessoa não pode fazer isso. Um novo login não muda nada.

**Sintaxe**

```python
raise NotAllowed("DETAIL")
```

**Exemplo**

```json
{"type": "/problems/not-allowed", "status": 403, "detail": "Only a manager may do this."}
```

**Cuidado:** Sem token, responda 401, e não 403. Do contrário, o cliente não descobre que um login ajudaria.

**Aprenda:** [Permissão em cada operação](../../modules/m05/permission-on-each-operation/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.4)

## 404 Not Found

Um código ou um número da requisição não existe: um produto, um depósito ou uma reserva.

**Sintaxe**

```python
raise NotFound("DETAIL")
```

**Exemplo**

```json
{"type": "/problems/not-found", "status": 404, "detail": "There is no product LAMP-E99."}
```

**Cuidado:** Um endereço que não existe também é 404, mas o `type` é `about:blank`. Olhe o `type` antes de culpar o código do produto.

**Aprenda:** [Registrar movimentações](../../modules/m04/recording-movements/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.5)

## 409 Conflict

A requisição faz sentido, mas não combina com o estado do estoque agora. A mesma requisição pode funcionar depois.

**Sintaxe**

```python
raise NotEnoughUnits("DETAIL", available=NUMBER)
```

**Exemplo**

```json
{"type": "/problems/reservation-closed", "status": 409,
 "detail": "The reservation was already delivered.", "state": "delivered"}
```

**Cuidado:** Devolva o valor que ajuda o cliente a decidir, como `available` ou `state`, e não só a palavra "conflito".

**Aprenda:** [Reservas](../../modules/m04/reservations/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.10)

## 413 Content Too Large

O corpo é maior que o limite de 16 KiB. Ele é recusado pelo cabeçalho, antes de o serviço ler o corpo.

**Sintaxe**

```python
if int(headers.get(b"content-length", b"0")) > LARGEST:
    refusal = problem("too-large", 413, "The body is too large", "DETAIL")
```

**Exemplo**

```json
{"type": "/problems/too-large", "status": 413, "detail": "The limit is 16384 bytes."}
```

**Cuidado:** Um corpo enviado em pedaços não tem tamanho para verificar. O Stockhouse recusa com 411, `length-required`.

**Aprenda:** [Limitar o que entra](../../modules/m05/limiting-input/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.14)

## 422 Unprocessable Content

A requisição está errada, seja qual for o estoque: um campo que falta, uma quantidade 0 ou um formato errado. Corrija antes de enviar de novo.

**Sintaxe**

```json
{"type": "/problems/invalid-request", "status": 422, "errors": [{"field": "NAME", "message": "TEXT"}]}
```

**Exemplo**

```json
{"type": "/problems/invalid-request", "status": 422,
 "errors": [{"field": "quantity", "message": "Input should be a valid integer"}]}
```

**Cuidado:** O tratamento original do FastAPI tem outro formato e devolve o valor enviado. O Stockhouse o substitui, porque esse valor poderia ser uma senha.

**Aprenda:** [Um só formato de erro](../../modules/m02/one-error-format/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.21)

## 500 Internal Server Error

O serviço tem um defeito. O cliente recebe um número, e o log com esse número diz qual foi o erro e onde.

**Sintaxe**

```json
{"type": "/problems/internal", "status": 500, "request": "NUMBER"}
```

**Exemplo**

```json
{"type": "/problems/internal", "title": "The service failed", "status": 500,
 "detail": "The failure was recorded. Trying again may not help.", "request": "0f4018862dfbf368"}
```

**Cuidado:** Nunca coloque o texto da exceção na resposta. Ele pode mostrar SQL, um caminho ou os dados de alguém.

**Aprenda:** [Diagnosticar uma falha](../../modules/m08/diagnosing-a-failure/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.6.1)

## 503 Service Unavailable

O banco não responde ou desistiu desta requisição. Espere e envie a mesma requisição com a mesma chave.

**Sintaxe**

```python
except (OperationalError, InterfaceError) as error:
    raise Unavailable from error
```

**Exemplo**

```json
{"type": "/problems/unavailable", "title": "The service cannot work now", "status": 503,
 "detail": "Nothing was changed. Try again later."}
```

**Cuidado:** Se a conexão cai durante o commit, ninguém sabe se a mudança foi salva. Só uma repetição com a mesma `Idempotency-Key` é segura.

**Aprenda:** [Repetição segura](../../modules/m04/safe-retries/README.pt-BR.md) · [Documentação](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.6.4)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Convenções da API](../api-conventions/README.pt-BR.md) · [Próxima: Padrões de banco de dados](../database-patterns/README.pt-BR.md)
