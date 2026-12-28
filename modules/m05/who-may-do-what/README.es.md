# Quién puede hacer qué

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Crear una tabla de roles y operaciones y encontrar los casos que nadie decidió

## Prerrequisitos

[Listas e informes](../../m04/lists-and-reports/README.es.md), con Stockhouse 0.3 activo en `my-stockhouse`, los datos de ejemplo cargados y el entorno activo en una segunda terminal.

## Conceptos

Marina escribió: "Solo algunas personas deberían poder corregir los números, y quiero saber quién lo hizo". Tu servicio no tiene respuesta para eso. No sabe quién está llamando, así que todo el mundo puede hacer todo.

La tentación es añadir un inicio de sesión ahora y decidir el resto ruta por ruta. Entonces cada ruta recibe la opinión de quien la escribió ese día. Primero va una tabla: una fila para cada operación, una columna para cada tipo de persona y un sí o un no en cada celda.

Añade una columna más, "Quién decidió". Guarda quién tomó la decisión, o la palabra "nadie". Esta columna hace el trabajo de verdad, porque separa una decisión de la clienta de una suposición tuya.

Ten pocos tipos de persona, porque cada rol nuevo trae más preguntas y más pruebas. Lumen tiene dos: `seller`, quien vende, y `manager`, quien gestiona.

## Ejemplos

Este módulo envía muchas peticiones, como personas distintas. Crea una herramienta pequeña, `call.py`, en la raíz de `my-stockhouse`. Evita el JSON en la línea de comandos, que cada terminal trata a su manera. Sustituye a `tools/call.py` de M04, que no conoce a las personas:

```python
"""Send one request to your own service, as nobody or as one of the sample people.

    python call.py nobody GET /products
    python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=1
"""
import json
import sys
import urllib.error
import urllib.request


def send(method, path, body=None, token=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request("http://127.0.0.1:8000" + path, data, method=method)
    request.add_header("Content-Type", "application/json")
    if token:
        request.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()


def log_in(username):
    return json.loads(send("POST", "/login", {"username": username, "password": "practice-only"})[1])["token"]


if __name__ == "__main__":
    who, method, path, *fields = sys.argv[1:]
    pairs = (field.split("=", 1) for field in fields)
    body = {name: int(value) if value.lstrip("-").isdigit() else value for name, value in pairs}
    print(*send(method, path, body or None, None if who == "nobody" else log_in(who)))
```

El inicio de sesión todavía no existe, así que por ahora solo funciona `nobody`. Corrige las lámparas sin decir quién eres, lee el historial y devuelve el número. Después pide al contrato la lista de operaciones, para que tu tabla no olvide ninguna:

```bash
python call.py nobody POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-5
python call.py nobody GET "/products/LAMP-E27/movements?limit=1"
python call.py nobody POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=5
python -c "from app.main import create_app; [print(method.upper(), path) for path, methods in create_app().openapi()['paths'].items() for method in methods]"
```

## Resultados esperados

Ejecutado en Linux con PostgreSQL 17 en Docker, a partir de los datos de ejemplo. Tus números cambian con lo que registraste en M04. Las respuestas de los dos primeros comandos:

```text
201 {"id":8,"sku":"LAMP-E27","warehouse":"NORTH","change":-5,"reason":"correction","balance":20}
200 {"items":[{"id":8,"warehouse":"NORTH","change":-5,"reason":"correction","created_at":"2026-12-28T02:21:10.580318Z"}],"next":8}
```

Cinco lámparas desaparecieron, y el historial dice cuándo, pero no quién. El último comando muestra 13 operaciones, de `POST /products` a `GET /ready`. Son las filas de tu tabla.

## Errores comunes

Escribir la tabla de memoria: la operación que olvidas es la que queda abierta. Ocultar un botón de la pantalla y llamarlo permiso: cualquiera puede enviar la petición sin la pantalla. Rellenar una celda dudosa con "sí, por ahora": nadie vuelve a ella.

## Seguridad

Cuando no lo sepas, escribe "no" y pregunta. Quien es rechazado por error se queja el mismo día. Quien puede hacer demasiado por error no dice nada. Hasta el final de este módulo, mantén el servicio solo en tu máquina.

## Actividad guiada

Crea `docs/roles.md` con esta tabla:

| Operación | Sin sesión | `seller` | `manager` | Quién decidió |
|---|---|---|---|---|
| Registrar una corrección | No | No | Sí | Marina: "solo gerentes" |

1. Añade las demás operaciones, además del inicio y el cierre de sesión, que llegan en la próxima lección. Una operación del contrato necesita más de una fila. ¿Cuál, y por qué?
2. Rellena la última columna usando solo `request.md`, `docs/requirements.md` y `docs/acceptance.md`. Escribe "nadie" donde no encuentres respuesta.
3. Para cada "nadie" que es asunto del negocio, escribe una pregunta para Marina que muestre un caso concreto. Las técnicas, decídelas tú.

Compara con la [respuesta](../answers/README.es.md#quién-puede-hacer-qué), que tiene las respuestas de Marina. Las próximas lecciones las siguen.

## Resumen

Una fila para cada operación, pocos roles y quién decidió cada celda. Las celdas con "nadie" son el resultado que buscabas.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Añadir inicio de sesión al servicio](../adding-login/README.es.md)
