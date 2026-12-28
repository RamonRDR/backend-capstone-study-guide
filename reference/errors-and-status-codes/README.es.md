# Errores y códigos de estado

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Los rechazos de Stockhouse: cuándo aparece cada uno y qué puede hacer el cliente. Los cuerpos aparecen acortados.

## 401 Unauthorized

El servicio no sabe quién llama: el token falta, es incorrecto o venció, o el inicio de sesión falló. Inicia sesión de nuevo.

**Sintaxis**

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer
```

**Ejemplo**

```json
{"type": "/problems/not-authenticated", "status": 401, "detail": "Log in first, and send the token."}
```

**Cuidado:** No digas si el error fue el usuario o la contraseña. La respuesta le contaría a una persona ajena qué usuarios existen.

**Aprende:** [Añadir inicio de sesión al servicio](../../modules/m05/adding-login/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.2)

## 403 Forbidden

El servicio sabe quién llama, y esa persona no puede hacerlo. Un nuevo inicio de sesión no cambia nada.

**Sintaxis**

```python
raise NotAllowed("DETAIL")
```

**Ejemplo**

```json
{"type": "/problems/not-allowed", "status": 403, "detail": "Only a manager may do this."}
```

**Cuidado:** Sin token, responde 401 y no 403. De lo contrario, el cliente no descubre que iniciar sesión ayudaría.

**Aprende:** [Permiso en cada operación](../../modules/m05/permission-on-each-operation/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.4)

## 404 Not Found

Un código o un número de la petición no existe: un producto, un almacén o una reserva.

**Sintaxis**

```python
raise NotFound("DETAIL")
```

**Ejemplo**

```json
{"type": "/problems/not-found", "status": 404, "detail": "There is no product LAMP-E99."}
```

**Cuidado:** Una dirección que no existe también es 404, pero su `type` es `about:blank`. Mira el `type` antes de culpar al código del producto.

**Aprende:** [Registrar movimientos](../../modules/m04/recording-movements/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.5)

## 409 Conflict

La petición tiene sentido, pero no encaja con el estado del stock ahora. La misma petición puede funcionar después.

**Sintaxis**

```python
raise NotEnoughUnits("DETAIL", available=NUMBER)
```

**Ejemplo**

```json
{"type": "/problems/reservation-closed", "status": 409,
 "detail": "The reservation was already delivered.", "state": "delivered"}
```

**Cuidado:** Devuelve el valor que ayuda al cliente a decidir, como `available` o `state`, y no solo la palabra "conflicto".

**Aprende:** [Reservas](../../modules/m04/reservations/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.10)

## 413 Content Too Large

El cuerpo supera el límite de 16 KiB. Se rechaza por la cabecera, antes de que el servicio lo lea.

**Sintaxis**

```python
if int(headers.get(b"content-length", b"0")) > LARGEST:
    refusal = problem("too-large", 413, "The body is too large", "DETAIL")
```

**Ejemplo**

```json
{"type": "/problems/too-large", "status": 413, "detail": "The limit is 16384 bytes."}
```

**Cuidado:** Un cuerpo enviado por partes no tiene un tamaño que comprobar. Stockhouse lo rechaza con 411, `length-required`.

**Aprende:** [Limitar lo que entra](../../modules/m05/limiting-input/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.14)

## 422 Unprocessable Content

La petición es incorrecta, sea cual sea el stock: un campo que falta, una cantidad 0 o un formato erróneo. Corrígela antes de enviarla de nuevo.

**Sintaxis**

```json
{"type": "/problems/invalid-request", "status": 422, "errors": [{"field": "NAME", "message": "TEXT"}]}
```

**Ejemplo**

```json
{"type": "/problems/invalid-request", "status": 422,
 "errors": [{"field": "quantity", "message": "Input should be a valid integer"}]}
```

**Cuidado:** El manejo original de FastAPI tiene otro formato y devuelve el valor enviado. Stockhouse lo reemplaza, porque ese valor podría ser una contraseña.

**Aprende:** [Un solo formato de error](../../modules/m02/one-error-format/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.21)

## 500 Internal Server Error

El servicio tiene un defecto. El cliente recibe un número, y el log con ese número dice qué error fue y dónde.

**Sintaxis**

```json
{"type": "/problems/internal", "status": 500, "request": "NUMBER"}
```

**Ejemplo**

```json
{"type": "/problems/internal", "title": "The service failed", "status": 500,
 "detail": "The failure was recorded. Trying again may not help.", "request": "0f4018862dfbf368"}
```

**Cuidado:** Nunca pongas el texto de la excepción en la respuesta. Puede mostrar SQL, una ruta o los datos de alguien.

**Aprende:** [Diagnosticar un fallo](../../modules/m08/diagnosing-a-failure/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.6.1)

## 503 Service Unavailable

La base de datos no responde o abandonó esta petición. Espera y envía la misma petición con la misma clave.

**Sintaxis**

```python
except (OperationalError, InterfaceError) as error:
    raise Unavailable from error
```

**Ejemplo**

```json
{"type": "/problems/unavailable", "title": "The service cannot work now", "status": 503,
 "detail": "Nothing was changed. Try again later."}
```

**Cuidado:** Si la conexión se corta durante el commit, nadie sabe si el cambio se guardó. Solo una repetición con la misma `Idempotency-Key` es segura.

**Aprende:** [Reintentos seguros](../../modules/m04/safe-retries/README.es.md) · [Documentación](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.6.4)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Convenciones de la API](../api-conventions/README.es.md) · [Siguiente: Patrones de base de datos](../database-patterns/README.es.md)
