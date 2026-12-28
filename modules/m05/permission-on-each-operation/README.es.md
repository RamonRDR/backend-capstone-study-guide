# Permiso en cada operación

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Proteger cada operación por rol y demostrar que una ruta nueva no queda abierta

## Prerrequisitos

[Añadir inicio de sesión al servicio](../adding-login/README.es.md), con el inicio de sesión funcionando y tu cambio deshecho. Para repasar los roles, mira [alcances y roles](https://github.com/RamonRDR/fastapi-study-guide/blob/v1.1.0/modules/m06/scopes-and-roles/README.es.md).

## Conceptos

Protegiste `/logout` escribiendo `dependencies=[Depends(someone)]` en su ruta. Podrías repetirlo en otras 11 rutas. El peligro es la próxima, que alguien escribe con prisa. Cuando hay que acordarse de la protección, olvidarla deja una puerta abierta, y nada parece roto.

Así que invierte el valor por defecto. Un router, `private`, pide un token en cada ruta. Otro, `public`, guarda las pocas que están abiertas a propósito. Para abrir algo, ahora alguien debe escribir la palabra `public`. Después, una prueba lee el contrato e intenta cada operación sin token.

Dos rechazos son distintos para el cliente:

- **401:** el servicio no sabe quién eres. Inicia sesión e inténtalo de nuevo.
- **403:** sabe quién eres, y la respuesta es no. Iniciar sesión otra vez no cambia nada.

¿Dónde vive cada regla? "Solo gerentes añaden productos" vale para la ruta entera, así que la ruta lo declara. "Solo gerentes corrigen" depende del `reason` en el cuerpo, así que es una regla de negocio y va a `app/rules.py`.

## Ejemplos

Empieza por las pruebas. Al principio de `tests/test_access.py`, añade el import y la lista. Pon las dos pruebas al final:

```python
import re

OPEN_ON_PURPOSE = {("GET", "/health"), ("GET", "/ready"), ("POST", "/login")}


def test_no_operation_is_open_by_accident(client):
    """It reads the list from the contract, so a route that someone adds tomorrow is also tried."""
    closed = 0
    for path, methods in client.get("/openapi.json").json()["paths"].items():
        for method in methods:
            if (method.upper(), path) in OPEN_ON_PURPOSE:
                continue
            for headers in ({}, {"Authorization": "Bearer wrong"}):
                response = client.request(method, re.sub(r"{\w+}", "1", path), headers=headers)
                assert response.status_code == 401, (method, path)
            closed += 1
    assert closed == 12


def test_only_a_manager_corrects(shop, as_seller):
    correction = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "correction", "quantity": -1}
    assert shop.post("/movements", json=correction, headers=as_seller).status_code == 403
    assert shop.post("/movements", json=correction).status_code == 201
```

Ejecútalas y mira cómo fallan las dos. Después, en `app/rules.py`, escribe la regla:

```python
def check_manager(role: str) -> None:
    if role != MANAGER:
        raise NotAllowed("Only a manager may do this.")


def check_reason(role: str, reason: str) -> None:
    """Sellers buy and sell. A correction changes the number without a customer or a supplier."""
    if reason == CORRECTION:
        check_manager(role)
```

En `app/stock.py`, importa `Person` de `app.access`. Solo cambia el comienzo de `record_movement`:

```python
def record_movement(engine: Engine, person: Person, sku: str, warehouse: str, reason: str, quantity: int,
                    key: str | None = None) -> dict:
    rules.check_reason(person.role, reason)
```

En `app/routes.py`, borra `router = APIRouter()` y pon esto después de la función `someone`:

```python
Someone = Annotated[access.Person, Depends(someone)]


def only_a_manager(person: Someone) -> None:
    rules.check_manager(person.role)


MANAGERS = [Depends(only_a_manager)]
public = APIRouter()
# Every route of this router asks for a token, also the one that someone adds tomorrow.
private = APIRouter(dependencies=[Depends(someone)], responses=refusals(401))
```

Reemplaza cada `@router.` por `@private.` y después `@private.post("/login"` por `@public.post("/login"`. Estas rutas cambian más:

```python
@private.post("/logout", status_code=204)

# add_product, and the same two changes in add_warehouse
@private.post("/products", status_code=201, response_model=schemas.Product, responses=refusals(403, 409, 422),
              dependencies=MANAGERS)

@private.post("/movements", status_code=201, response_model=schemas.RecordedMovement,
              responses=refusals(403, 404, 409, 422))
def record_movement(body: schemas.NewMovement, database: Database, person: Someone, key: Key = None) -> dict:
    return stock.record_movement(database, person, **body.model_dump(), key=key)
```

En `app/main.py`, importa `private` y `public` en lugar de `router` e incluye los dos. Copia las pruebas de las reglas, ejecuta todo, reinicia y prueba:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_rules.py tests/test_rules.py
python -m pytest -q
python call.py nobody GET /products
python call.py ana GET "/products?limit=1"
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-1
python call.py marina POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-1
python call.py marina POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=1
```

## Resultados esperados

Una prueba antigua falla: `test_without_the_database_the_refusal_has_the_same_format` esperaba 503 y recibió 401. No envía token, así que ahora nadie pregunta a la base de datos. El comportamiento nuevo es correcto. En esa prueba, añade `headers={"Authorization": "Bearer any"}` a la petición, y el resultado es `115 passed`. Las peticiones, en Linux con PostgreSQL 17 en Docker:

```text
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"Log in first, and send the token."}
200 {"items":[{"sku":"CABLE-10","name":"Cable, 10 metres","quantity":65,"available":65}],"next":"CABLE-10"}
403 {"type":"/problems/not-allowed","title":"Not allowed","status":403,"detail":"Only a manager may do this."}
201 {"id":10,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"correction","balance":24}
201 {"id":11,"sku":"LAMP-E27","warehouse":"NORTH","change":1,"reason":"correction","balance":25}
```

## Errores comunes

Responder 403 a quien no tiene token: el cliente no descubre que iniciar sesión ayudaría. Cambiar el 503 de la prueba antigua por 401 solo para que pase: entonces nada prueba ya la base de datos caída. Leer el rol del cuerpo o de una cabecera del cliente: quien quiere corregir escribe `manager`.

## Seguridad

El rol se lee de la base de datos en cada petición, así que una persona desactivada pierde el acceso al instante. Esto cuesta una consulta corta, y es el motivo de la elección de la lección anterior.

## Actividad guiada

Haz un commit. Después, una persona del equipo añade un informe rápido al final de `app/routes.py`:

```python
@public.get("/sold")
def sold(database: Database) -> dict:
    return {"sold": 32}
```

1. Predice qué dice `python -m pytest -q tests/test_access.py` y ejecútalo.
2. Cambia `public` por `private`. ¿La prueba queda satisfecha? ¿Qué te pide ahora?
3. Vuelve a `public` y escribe `include_in_schema=False` en la ruta. Predice y ejecuta. Después escribe una prueba pequeña que cierre ese hueco.

Al final, elimina la ruta `/sold` y compara con la [respuesta](../answers/README.es.md#permiso-en-cada-operación).

## Resumen

Cerrado por defecto, abierto a propósito, y una prueba que pregunta al propio contrato. La ruta decide por el rol, y las reglas deciden cuando la respuesta depende del cuerpo.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Añadir inicio de sesión al servicio](../adding-login/README.es.md) · [Siguiente: Limitar lo que entra](../limiting-input/README.es.md)
