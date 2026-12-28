# Secretos del servicio

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Mantener los secretos del servicio fuera del código, los logs y los errores

## Prerrequisitos

[Limitar lo que entra](../limiting-input/README.es.md), con una prueba que falla: la que trata de un defecto del servicio. Para saber más sobre el tema, mira [secretos y protección](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/secrets-and-hardening/README.es.md).

## Conceptos

Stockhouse tiene tres secretos: la dirección de la base de datos, que lleva una contraseña; las contraseñas de las personas; y los tokens. No escribiste ninguno en el código. Se filtran de otras formas: una línea que alguien añadió para entender un problema, un error que muestra demasiado, un comando que la terminal recuerda.

Así que la pregunta no es "¿dónde lo guardo?", sino "¿dónde podría aparecer?":

| Lugar | Qué lo impide en Stockhouse |
|---|---|
| La configuración, cuando se muestra | `repr=False` en `app/settings.py` |
| La base de datos, cuando se copia | Solo hashes de contraseñas y tokens |
| La dirección de una petición, que el servidor escribe en su log | El token va en la cabecera |
| Una respuesta de error | Un solo formato, sin el valor enviado |
| El log del servicio | Ninguna línea escribe un cuerpo, y una prueba busca los secretos |
| El historial de la terminal | `app/users.py` pide la contraseña y nunca la recibe como argumento |
| Git | Lee `git status` y busca antes de cada commit |

Un error inesperado tiene dos lectores. Quien repara el servicio necesita los detalles, así que van al log. El cliente no puede hacer nada con ellos, así que recibe solo que el servicio falló.

## Ejemplos

En `app/errors.py`, añade la función y regístrala al final de `add_errors`:

```python
def unexpected(request: Request, error: Exception) -> JSONResponse:
    """A defect of the service. The server writes the details in its log, and the client receives none of them."""
    return problem("internal", 500, "The service failed", "The failure was recorded. Trying again may not help.")


# At the end of add_errors:
    app.add_exception_handler(Exception, unexpected)
```

Ahora la prueba que busca los secretos. En `tests/test_access.py`, añade los imports al principio y las dos pruebas al final:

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

Ejecuta las pruebas, reinicia el servicio y mira algunos de los lugares. En PowerShell, escribe `curl.exe`:

```bash
python -m pytest -q
python -c "from app.settings import load_settings; from app.database import build_engine; s = load_settings(); print(s); print(build_engine(s.database_url).url)"
curl "http://127.0.0.1:8000/products?token=my-secret-token"
git grep -n practice-only
git log --oneline -S practice-only
```

## Resultados esperados

Las pruebas terminan con `140 passed`. La configuración y la dirección ocultan la contraseña. Esto se ejecutó en Linux con PostgreSQL 17 en Docker:

```text
Settings()
postgresql+psycopg://stockhouse:***@127.0.0.1:5433/stockhouse
```

La petición con el token en la dirección recibe 401. Pero mira la terminal del servicio. El token está ahí, y los logs se copian, se envían y se guardan durante meses:

```text
INFO:     127.0.0.1:41746 - "GET /products?token=my-secret-token HTTP/1.1" 401 Unauthorized
```

`git grep` encuentra la contraseña pública en `compose.yaml`, `call.py`, `app/seed.py` y en las pruebas, y `git log -S` encuentra los commits que la trajeron o la quitaron. Aquí es lo esperado. Con una contraseña real, cada línea sería un problema.

## Errores comunes

Borrar un secreto en un commit nuevo: el commit antiguo todavía lo tiene. Cambia el secreto primero y después limpia. Ocultar el error también del log: el cliente está protegido, y nadie puede reparar el servicio. Escribir solo "Internal Server Error" como texto: un cliente que lee JSON se rompe en el peor momento.

## Seguridad

El comando que define `STOCKHOUSE_DATABASE_URL` queda en el historial de tu terminal. Con la contraseña pública no hace daño. Con una real, cárgala desde un archivo fuera del repositorio que solo tú puedas leer, o desde el lugar donde tu equipo guarda los secretos.

## Actividad guiada

Haz un commit. Después planta cada fuga por separado, predice si una prueba la encuentra, ejecuta las pruebas y deshazla:

1. En `login` de `app/routes.py`, antes del `return`: `__import__("logging").getLogger("stockhouse").info("login: %s", body)`.
2. En `invalid` de `app/errors.py`, `"value": one["input"]` al lado de `"message"`.
3. En el mismo lugar del punto 1: `print("login:", body)`.

Una de ellas pasa todas las pruebas. Escribe la prueba que la encuentra, en un archivo nuevo, `tests/test_secrets.py`. La última fuga es real, y nadie la plantó. Ejecuta el comando de abajo, escribe cualquier contraseña de 12 caracteres o más y lee el final del error. ¿Qué aparece ahí, y qué argumento de `create_engine` lo oculta?

```bash
python -m app.users add aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa seller
```

Compara con la [respuesta](../answers/README.es.md#secretos-del-servicio).

## Resumen

Pregunta dónde podría aparecer un secreto y búscalo ahí con una prueba. El log recibe los detalles, el cliente recibe un rechazo corto, y ninguno de los dos recibe una contraseña.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Limitar lo que entra](../limiting-input/README.es.md) · [Siguiente: Registrar quién lo hizo](../who-did-it/README.es.md)
