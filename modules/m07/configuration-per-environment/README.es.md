# Configuración por entorno

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Ejecutar la misma imagen en dos entornos y detenerla cuando falta una configuración

## Prerrequisitos

[Todo con un comando](../everything-with-one-command/README.es.md), con todo en commits y el entorno activo. La configuración y la actividad solo necesitan Python. El ensayo de la tienda necesita Docker: sin él, lee su salida.

## Conceptos

Tu práctica usa una contraseña pública y dos personas de ejemplo cuya contraseña también es pública. Aquí son buenas. En la tienda, cualquiera de ellas abriría el inventario a quien leyera tu repositorio.

Dos imágenes, una para cada lugar, no ayudarían: lo que probaste no sería lo que se ejecuta. Así que la imagen es una, y la configuración cambia. La pregunta es qué pasa el día en que alguien **olvida** una configuración:

| Diseño | Alguien olvida | Resultado |
|---|---|---|
| Una configuración activa la protección en la tienda | La tienda queda abierta | Nadie lo nota |
| Una configuración desactiva la protección para la práctica | La práctica no inicia | Un mensaje dice qué hacer |

Elige el segundo: el lado estricto es el predeterminado. El costo es una variable más para todos los que practican. La dirección, que lleva una contraseña, también puede venir de un archivo, porque las variables de un contenedor aparecen en `docker inspect`.

## Ejemplos

Copia las pruebas y mira cómo fallan. Tu prueba de los espacios, de M00, estaba al final de este archivo: vuelve a ponerla.

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/tests/test_settings.py tests/
python -m pytest -q tests/test_settings.py
```

En `app/settings.py`, trae del hito las constantes, el `import Path` y la función `read_address`, y conserva en ella tu `.strip()`, después de `environment.get(DATABASE_URL, "")`. Después escribe la decisión:

```python
# In Settings, below database_url:
    practice: bool = False


# The body of load_settings:
    kind = environment.get(ENVIRONMENT, SHOP)
    if kind not in (PRACTICE, SHOP):
        raise RuntimeError(f"{ENVIRONMENT} must be {PRACTICE} or {SHOP}")
    url = read_address(environment)
    if not url.startswith(PREFIX):
        raise RuntimeError(f"{DATABASE_URL} must be set and start with {PREFIX}")
    if kind == SHOP and PUBLIC_PASSWORD in url:
        raise RuntimeError(f"The password in {DATABASE_URL} is public. Choose another one, "
                           f"or set {ENVIRONMENT}={PRACTICE} on your own machine")
    return Settings(database_url=url, practice=kind == PRACTICE)
```

Los datos de ejemplo también deben rechazar la tienda. Copia el resto y ejecuta el seed:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/app/seed.py app/
cp ../backend-capstone-study-guide/stockhouse/0.6/.gitignore .
cp ../backend-capstone-study-guide/stockhouse/0.6/compose.shop.yaml .
cp ../backend-capstone-study-guide/stockhouse/0.6/tools/new_secrets.py tools/
python -m app.seed
```

Se detiene: eres la primera persona que lo olvidó. De ahora en adelante, cada terminal necesita esta variable junto a la dirección. En Bash:

```bash
export STOCKHOUSE_ENVIRONMENT=practice
```

En PowerShell:

```powershell
$env:STOCKHOUSE_ENVIRONMENT = "practice"
```

Ejecuta todas las pruebas. Después ensaya la tienda con la imagen que ya tienes, llamada `dev`. En Bash, primero ejecuta `export STOCKHOUSE_VERSION=dev`, y en PowerShell `$env:STOCKHOUSE_VERSION = "dev"`:

```bash
docker compose up --build --detach --wait
python tools/new_secrets.py
docker compose --file compose.shop.yaml up --detach --wait
docker inspect stockhouse-api-1 stockhouse-shop-api-1 --format "{{.Image}} {{.Config.Env}}"
docker compose --file compose.shop.yaml exec api python -m app.seed
```

## Resultados esperados

Ejecutado en Linux con Docker. El error del seed y los dos contenedores, acortados:

```text
RuntimeError: The password in STOCKHOUSE_DATABASE_URL is public. Choose another one, or set STOCKHOUSE_ENVIRONMENT=practice on your own machine

sha256:e19ef98e274d... [STOCKHOUSE_DATABASE_URL=postgresql+psycopg://stockhouse:practice-only@database:5432/stockhouse STOCKHOUSE_ENVIRONMENT=practice ...]
sha256:e19ef98e274d... [STOCKHOUSE_DATABASE_URL_FILE=/run/secrets/database_url ...]

The sample people have a public password. Load them only with STOCKHOUSE_ENVIRONMENT=practice.
```

La imagen es la misma en las dos líneas. En la tienda, `docker inspect` muestra dónde está el secreto, y no el secreto. La tienda responde en el puerto 8080.

## Errores comunes

Definir `practice` en la tienda "porque lo dijo el mensaje": el mensaje dice **on your own machine** (en tu propia máquina). Escribir `if kind != "production"`: un error al teclear pasa a ser el lado abierto. "Permission denied" en Linux: los archivos de `secrets` deben ser legibles para el usuario 10001 del contenedor. Mostrar la dirección en el error: tiene la contraseña.

## Seguridad

Comprueba que `git status` no lista `secrets`. El archivo protege de Git y de `docker inspect`, pero no de alguien que controla la máquina o puede ejecutar comandos en el contenedor. Esto es un ensayo: habla HTTP, solo con tu máquina.

## Actividad guiada

1. Para cada línea, predice: ¿el servicio inicia, o qué configuración nombra el mensaje? `PUBLIC` es una dirección con `practice-only`, y `OTHER` tiene otra contraseña. Guárdalo como `try_settings.py` y ejecútalo.

```python
from app.settings import load_settings

PUBLIC = "postgresql+psycopg://stockhouse:practice-only@localhost/stockhouse"
OTHER = "postgresql+psycopg://stockhouse:k7Vq-example@localhost/stockhouse"

for number, environment in enumerate([
    {"STOCKHOUSE_DATABASE_URL": PUBLIC, "STOCKHOUSE_ENVIRONMENT": "practice"},
    {"STOCKHOUSE_DATABASE_URL": PUBLIC},
    {"STOCKHOUSE_DATABASE_URL": OTHER},
    {"STOCKHOUSE_DATABASE_URL": OTHER, "STOCKHOUSE_ENVIRONMENT": "production"},
    {"STOCKHOUSE_DATABASE_URL": OTHER, "STOCKHOUSE_DATABASE_URL_FILE": "secrets/database_url"},
    {"STOCKHOUSE_DATABASE_URL": OTHER.replace("k7Vq-example", "123456")},
], start=1):
    try:
        print(number, "starts:", load_settings(environment))
    except RuntimeError as error:
        print(number, "stops:", error)
```

2. ¿Cuál de los resultados incomoda, y qué harías al respecto?
3. La tienda está activa. Alguien borra la carpeta `secrets` y ejecuta `new_secrets.py` otra vez. Predice qué pasa en el próximo inicio y por qué la herramienta se niega a reemplazar los archivos. Con Docker, ejecuta `docker compose --file compose.shop.yaml down` y pruébalo.
4. Escribe la decisión 0009 con tus palabras y, en `docs/security.md`, pasa la línea de las personas de ejemplo de abierto a protegido.

Elimina el ensayo con `docker compose --file compose.shop.yaml down --volumes`, borra `secrets` y `try_settings.py` y haz el commit. Quita también `STOCKHOUSE_VERSION` de la terminal, o tendrá prioridad sobre cualquier `.env`: `unset STOCKHOUSE_VERSION` en Bash, `Remove-Item Env:STOCKHOUSE_VERSION` en PowerShell. Compara con la [respuesta](../answers/README.es.md#configuración-por-entorno).

## Resumen

Una imagen, configuraciones distintas. Decide qué pasa cuando alguien olvida, elige el lado estricto, detente al inicio y nombra la configuración sin mostrar su valor.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Todo con un comando](../everything-with-one-command/README.es.md) · [Siguiente: Cuándo migrar](../when-to-migrate/README.es.md)
