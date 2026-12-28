# Todo con un comando

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Iniciar la API y la base de datos desde una copia limpia con un comando

## Prerrequisitos

[Una imagen para Stockhouse](../an-image-for-stockhouse/README.es.md), con todo en commits y el servicio de `uvicorn` detenido, porque hace falta el puerto 8000. Sin Docker, lee las salidas y responde en papel los puntos 1 a 3 de la actividad.

## Conceptos

Para iniciar Stockhouse hoy, una persona inicia PostgreSQL, espera, define la dirección, migra e inicia el servicio, en ese orden. Quien olvida la migración ve 503. Quien no espera ve un error de conexión. Unas instrucciones con un orden dentro son un programa que las personas ejecutan a mano.

`compose.yaml` escribe ese orden. Tiene tres servicios, y cada uno espera un **hecho**, no un tiempo:

| Servicio | Espera | Después |
|---|---|---|
| `database` | Nada | Sigue activo y dice cuándo responde |
| `migrate` | `service_healthy`: la base de datos responde | Se ejecuta una vez y termina |
| `api` | `service_completed_successfully`: la migración terminó con 0 | Sigue activo y está sano cuando `/ready` responde 200 |

`migrate` y `api` usan la misma imagen con comandos distintos. Los dos se ejecutan con archivos que no pueden cambiar (`read_only`) y sin los poderes extra de Linux (`cap_drop`), porque el servicio no necesita ninguno de los dos. El costo es un archivo más que mantener correcto. A cambio, se prueba cada vez que alguien inicia el proyecto.

## Ejemplos

El nuevo `compose.yaml` ocupa el lugar del de M00. El nombre del proyecto y el volumen son los mismos, así que tus datos se conservan:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/compose.yaml .
docker compose up --build --detach --wait
docker compose ps --all --format "table {{.Service}}\t{{.Status}}\t{{.Ports}}"
docker compose run --rm api python -m app.seed
```

Después pregunta, como hace un cliente. En PowerShell, escribe `curl.exe`:

```bash
curl http://127.0.0.1:8000/ready
docker compose exec api id -u
```

## Resultados esperados

Ejecutado en Linux con Docker y acortado. El inicio completo tardó 6 s aquí, con los paquetes ya en una capa:

```text
SERVICE    STATUS                     PORTS
api        Up 2 seconds (healthy)     127.0.0.1:8000->8000/tcp
database   Up 9 seconds (healthy)     127.0.0.1:5433->5432/tcp
migrate    Exited (0) 3 seconds ago

0 movements added.
{"status":"ready"}
10001
```

`Exited (0)` es el resultado bueno para `migrate`: hizo su trabajo y se fue. Con una base de datos nueva, el seed dice `7 movements added.` De ahora en adelante, para trabajar fuera del contenedor, inicia solo la base de datos con `docker compose up --detach --wait database`.

## Errores comunes

"Port is already allocated": `uvicorn` sigue activo, o define `STOCKHOUSE_PORT` con otro número. Cambiar el código e iniciar sin `--build`: se ejecuta la imagen antigua, y el cambio "no funciona". Leer `Exited (0)` como un fallo. Olvidar `--wait`: el comando vuelve antes de que el servicio esté listo, y el siguiente falla.

## Seguridad

Todos los puertos están abiertos solo a `127.0.0.1`. Sin esa dirección delante, el puerto quedaría abierto a tu red, con una contraseña pública detrás. `docker compose down` conserva los datos. `docker compose down --volumes` borra la base de datos del proyecto de esa carpeta.

## Actividad guiada

Haz el commit. Después crea una segunda copia, que puedes romper sin tocar tus datos:

```bash
git clone . ../stockhouse-clean
cd ../stockhouse-clean
```

Compose lee un archivo `.env` de la carpeta. Créalo allí, con otro nombre, otra imagen y otros puertos:

```text
COMPOSE_PROJECT_NAME=stockhouse-clean
STOCKHOUSE_VERSION=clean
STOCKHOUSE_PORT=8001
STOCKHOUSE_DB_PORT=5434
```

Iníciala con el mismo comando. Después predice y prueba. Entre los puntos, ejecuta `docker compose down --volumes` y `git restore compose.yaml`.

1. `docker compose exec api touch /srv/stockhouse/x`, y después lo mismo con `/tmp/x`. ¿Qué harías si un día el servicio necesitara escribir un archivo?
2. En la dirección, cambia `@database:5432` por `@127.0.0.1:5432`, "porque la base de datos está en mi máquina". ¿Qué servicio falla primero, y qué pasa con `api`?
3. En `migrate`, cambia `service_healthy` por `service_started`. Inicia desde una base de datos vacía tres veces. ¿Aceptarías este cambio si funciona?

Al final, ejecuta `docker compose down --volumes` allí, vuelve a `my-stockhouse` y borra la carpeta `stockhouse-clean`. Compara con la [respuesta](../answers/README.es.md#todo-con-un-comando).

## Resumen

Un comando inicia todo porque el orden está escrito como hechos: la base de datos responde, la migración salió bien, el servicio está listo. Un paso que falla detiene a los que siguen.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Una imagen para Stockhouse](../an-image-for-stockhouse/README.es.md) · [Siguiente: Configuración por entorno](../configuration-per-environment/README.es.md)
