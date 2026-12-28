# Logs que responden preguntas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Seguir una petición en los logs sin registrar datos personales ni secretos

## Prerrequisitos

[Prueba en una máquina limpia](../../m07/a-clean-machine/README.es.md), con Stockhouse 0.6 en `my-stockhouse`, todo en commits y todas las pruebas pasando. En cada terminal nueva, define la dirección de la base de datos y `STOCKHOUSE_ENVIRONMENT=practice`, como en M07.

## Conceptos

Ana dice: "una venta falló esta mañana". Hoy el log responde con líneas como esta, donde M05 encontró un token:

```text
INFO:     127.0.0.1:34064 - "GET /products?token=my-secret-token HTTP/1.1" 401 Unauthorized
```

No tiene hora, no dice quién llamó y repite todo lo que vino en la dirección. Dice muy poco y demasiado a la vez.

El log nuevo escribe una línea de JSON por cada petición, con cuatro decisiones:

- **Un número para cada petición**, enviado también al cliente en la cabecera `X-Request-ID`. Une la queja, la respuesta y las líneas.
- **El servicio elige el número.** Uno que viene de fuera podría repetirse o meter algo en el log.
- **La ruta y no la dirección:** `/products/{sku}/balances`, sin los valores.
- **El `id` de la persona y no el nombre.** Quien puede leer la tabla `users` puede encontrar a la persona, así que el log todavía necesita protección.

El costo: una pregunta sobre un valor, como "¿qué producto era?", no tiene respuesta en el log.

## Ejemplos

Copia los archivos terminados. El `Dockerfile` nuevo solo apaga el log de uvicorn:

```bash
cp ../backend-capstone-study-guide/stockhouse/1.0/app/logs.py app/
cp ../backend-capstone-study-guide/stockhouse/1.0/app/errors.py app/
cp ../backend-capstone-study-guide/stockhouse/1.0/tests/test_logs.py tests/
cp ../backend-capstone-study-guide/stockhouse/1.0/tests/test_layers.py tests/
cp ../backend-capstone-study-guide/stockhouse/1.0/tests/test_limits.py tests/
cp ../backend-capstone-study-guide/stockhouse/1.0/Dockerfile .
```

En `app/logs.py`, busca `# The pattern of the route`. Cambia ese comentario y las cuatro líneas de abajo, hasta `user=scope.get("user_id"))`, por la versión que la mayoría escribiría primero:

```python
            record(logging.INFO, "request", method=scope["method"], route=scope["path"], status=status)
```

Ahora conéctalo en `app/main.py`. Añade `import logging`, importa `logs` junto a `__version__` y `unexpected` junto a `add_errors`. Las cuatro líneas nuevas son las que tienen `logs.`:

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

Ejecuta `python -m pytest -q tests/test_logs.py`. Cuatro pruebas fallan, y cada una señala algo que la primera versión olvidó: los valores de la dirección, la persona, el nivel de un fallo y el ruido de las comprobaciones de salud. Escribe la versión final en el lugar de tu línea:

```python
            # The pattern of the route, such as /products/{sku}. An unknown address has none, and is not copied here.
            route = getattr(scope.get("route"), "path", None)
            if status >= 400 or route not in QUIET:
                record(logging.ERROR if status >= 500 else logging.INFO, "request", method=scope["method"], route=route,
                       status=status, ms=round((time.perf_counter() - start) * 1000), user=scope.get("user_id"))
```

Una prueba todavía falla, porque nadie le dice al log quién llamó. En `app/routes.py`, cambia `someone`:

```python
def someone(request: Request, database: Database, token: Token) -> access.Person:
    person = access.person_of(database, token)
    request.scope["user_id"] = person.id  # for the log, which keeps the number and never the name
    return person
```

En `call.py`, añade el número a las dos líneas `return` de `send`, para verlo después de cada respuesta:

```python
            return response.status, response.read().decode(), response.headers["X-Request-ID"]
        # and in the except
        return error.code, error.read().decode(), error.headers["X-Request-ID"]
```

## Resultados esperados

La suite completa termina con `199 passed`, más tus propias pruebas. Inicia el servicio sin el log de uvicorn y envía nuestras líneas a un archivo fuera del repositorio. Si el contenedor `api` de M07 está activo, detenlo antes con `docker compose stop api`:

```bash
python -m uvicorn app.main:create_app --factory --no-access-log > ../service.log
```

En la otra terminal, Ana intenta vender demasiado:

```bash
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=500
```

```text
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"25 units of LAMP-E27 are available in NORTH.","available":25} 9e29f7adcbafe2ef
```

Busca tu número, en Bash y en PowerShell:

```bash
grep 9e29f7adcbafe2ef ../service.log
```

```powershell
Select-String 9e29f7adcbafe2ef ../service.log
```

```json
{"time": "2026-12-28T08:17:59.436+00:00", "level": "info", "event": "request", "request": "9e29f7adcbafe2ef", "method": "POST", "route": "/movements", "status": 409, "ms": 22, "user": 2}
```

Ejecutado en Linux con PostgreSQL 17 en Docker. El usuario 2 es Ana. Un rechazo tiene el nivel `info`, porque el servicio funcionó. En un contenedor, las mismas líneas vienen de `docker compose logs --no-log-prefix api`.

## Errores comunes

"La respuesta no tiene número": falta el middleware en `main.py`, o un servicio antiguo sigue activo. Registrar todo "por si acaso": la línea útil desaparece, y un día entra un secreto. Escribir 409 como error: pronto nadie mira los errores. Añadir `RequestLog` antes de `BodyLimit`: los rechazos del límite quedarían sin línea.

## Seguridad

Las contraseñas, los tokens y la dirección de la base de datos nunca van a un log. La [lista de OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) tiene más ejemplos. Deja `service.log` fuera de Git y bórralo cuando termines.

## Actividad guiada

1. Alguien pide más campos en la línea. Para cada uno, decide sí o no, con el motivo: el cuerpo de la petición, la `reference` de una reserva, el `sku`, el nombre de usuario, el `type` de un rechazo.
2. Usando solo la línea de arriba, escribe qué puedes decirle a Ana sobre la venta que falló y qué no. ¿La base de datos sabría el resto? ¿Y en una venta aceptada?
3. Acepta por un momento el número del cliente, con la línea de abajo en `app/logs.py`. Reinicia el servicio y envía las dos peticiones. ¿Qué encuentra ahora una búsqueda de ese número? ¿Qué prueba lo nota? Deshazlo:

```python
        number = dict(scope["headers"]).get(b"x-request-id", b"").decode() or secrets.token_hex(8)
```

```bash
curl -H "X-Request-ID: 9f2c41d07be35a18" http://127.0.0.1:8000/products
curl -H "X-Request-ID: 9f2c41d07be35a18" http://127.0.0.1:8000/no-such-address
```

4. Añade este defecto a la lista en `tools/defects.json`, después de una coma, y ejecuta `python tools/judge.py "the log"`. Después registra la decisión en `docs/decisions` y haz un commit:

```json
{"name": "the log repeats the address with its values", "file": "app/logs.py", "old": "route = getattr(scope.get(\"route\"), \"path\", None)", "new": "route = scope[\"path\"]"}
```

En PowerShell, escribe `curl.exe`. Compara con la [respuesta](../answers/README.es.md#logs-que-responden-preguntas). Para la idea en general, mira [request IDs y logs](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m06/observability/README.es.md).

## Resumen

Una línea por cada petición, con un número que el cliente también recibe. Escribe lo que ayuda a encontrar un fallo, deja fuera los valores y haz que una prueba busque lo que nunca debe aparecer.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Diagnosticar un fallo](../diagnosing-a-failure/README.es.md)
