# Añadir inicio de sesión al servicio

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Añadir inicio de sesión con contraseñas en hash y tokens cortos sin cambiar las reglas de negocio

## Prerrequisitos

[Quién puede hacer qué](../who-may-do-what/README.es.md), con `docs/roles.md` y `call.py` en `my-stockhouse`, y todo en commits. Para repasar cómo funcionan los tokens, mira [tokens](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/tokens/README.es.md).

## Conceptos

El servicio ya funciona, y las 108 pruebas del hito 0.3 lo dicen. El inicio de sesión debe llegar al lado de las reglas de las existencias, no dentro de ellas. Hay una demostración sencilla: `app/stock.py` y `app/catalog.py` no cambian en esta lección, y las pruebas antiguas siguen pasando.

Dos elecciones necesitan un motivo que sea de este proyecto:

- **La contraseña** se guarda con scrypt, que viene con Python. Argon2id es la primera opción de la [guía de OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), pero sería una dependencia más que actualizar. La misma guía acepta scrypt con 16 MiB, 8 y 5.
- **El token** es un valor aleatorio, válido durante una hora, y la tabla guarda solo su hash. Un token firmado ahorraría una consulta por petición, pero sigue siendo válido hasta que expira y necesita una clave de firma que proteger. Quien deja la tienda debe perder el acceso el mismo día, y solo hay un servicio.

El rechazo también es una decisión. "Este usuario no existe" ayudaría a alguien a reunir nombres. Así que un usuario equivocado y una contraseña equivocada reciben la misma respuesta, después del mismo trabajo.

## Ejemplos

Copia las partes terminadas. La migración y los modelos también traen las columnas de quién hizo cada cambio, que esperan vacías hasta [Registrar quién lo hizo](../who-did-it/README.es.md):

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/migrations/versions/0004_users_and_authors.py migrations/versions/0004_users_and_authors.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/models.py app/models.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/access.py app/access.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/users.py app/users.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/seed.py app/seed.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/conftest.py tests/conftest.py
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_database.py tests/test_database.py
```

Lee `app/access.py`. Esta es la función de la que trata la lección:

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

Ahora conéctala. En `app/rules.py`, añade los roles y dos rechazos, junto a las líneas parecidas:

```python
SELLER, MANAGER = "seller", "manager"


class NotAuthenticated(Refusal):
    pass


class NotAllowed(Refusal):
    pass
```

En `app/errors.py`, añade dos líneas a `PROBLEMS` y cambia `refused`. Un 401 debe decir cómo autenticarse:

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

Añade estas dos clases a `app/schemas.py`:

```python
class Login(BaseModel):
    username: str
    password: str


class LoggedIn(BaseModel):
    token: str
    expires_in: Annotated[int, Field(description="In seconds.")]
    role: Literal["seller", "manager"]
```

En `app/routes.py`, importa `access` de `app` y `HTTPBearer` de `fastapi.security`. Después añade dos líneas a `DESCRIPTIONS` y el resto a continuación de `router = APIRouter()`:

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

En `FORBIDDEN` de `tests/test_layers.py`, añade `"access.py": WEB,` y `"users.py": WEB,`. Después crea `tests/test_access.py`:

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

Migra, carga las personas de ejemplo y ejecuta las pruebas. Después reinicia el servicio e inicia sesión:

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

Las pruebas terminan con `112 passed`, o algunas más si conservaste pruebas tuyas de M04, y `git diff` no muestra nada: las reglas no se movieron. Ejecutado en Linux con PostgreSQL 17 en Docker:

```text
200 {"token":"Ux2kYvfGkcqKZT4xObJjku38fCFmVR7_BhPql_Mv-L8","expires_in":3600,"role":"seller"}
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"The user or the password is wrong."}
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"The user or the password is wrong."}
username  role     password
marina    manager  stockhouse-sample$2898b7843599
ana       seller   stockhouse-sample$2898b7843599
(2 rows)
```

Las dos personas de ejemplo muestran el mismo salt porque `app/seed.py` guarda un hash fijo. Una persona real recibe un salt nuevo. Las demás operaciones siguen abiertas: la próxima lección las cierra.

## Errores comunes

"database not migrated" en `/ready`: los modelos nuevos necesitan la migración 0004. La contraseña correcta de `ana` es rechazada: ejecuta `python -m app.seed` otra vez, porque las personas son nuevas en ese archivo. Iniciar sesión en cada prueba: cada comprobación es lenta a propósito, así que `conftest.py` crea el token directamente.

## Seguridad

La contraseña `practice-only` es pública, así que `marina` y `ana` existen solo para practicar. Una contraseña en la línea de comandos queda en el historial de la terminal. Hazlo solo con esta. Para una persona real, `python -m app.users add bruno seller` pide la contraseña sin mostrarla.

## Actividad guiada

Los dos rechazos tienen el mismo texto. ¿Tardan lo mismo? Guarda esto como `timing.py`:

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

1. Ejecútalo y anota los dos números.
2. A una persona del equipo le parece extraña la línea con `NOBODY` y simplifica: justo después de la primera consulta, `if user is None:` lanza el mismo rechazo. Predice los números nuevos y el resultado de las pruebas. Haz el cambio, reinicia, mide y deshazlo.
3. Escribe `docs/decisions/0006-passwords-with-scrypt-and-tokens-in-the-database.md` con tus palabras y añádelo a la lista. Incluye una situación que te haría elegir tokens firmados.

Compara con la [respuesta](../answers/README.es.md#añadir-inicio-de-sesión-al-servicio). Borra `timing.py` y haz un commit.

## Resumen

El inicio de sesión llegó al lado de las reglas, y las pruebas antiguas lo demuestran. Un usuario equivocado y una contraseña equivocada se ven iguales en el texto y en el tiempo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Quién puede hacer qué](../who-may-do-what/README.es.md) · [Siguiente: Permiso en cada operación](../permission-on-each-operation/README.es.md)
