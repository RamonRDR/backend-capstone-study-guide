# Una imagen para Stockhouse

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Construir una imagen pequeña que se ejecuta sin root y contiene solo lo que el servicio necesita

## Prerrequisitos

[Evaluar la suite](../../m06/judging-the-suite/README.es.md), con el hito 0.5 en `my-stockhouse` y todo en commits. Este módulo usa Docker con Compose en sus partes de contenedores. Sin Docker, lee las salidas mostradas y haz las partes que se ejecutan con Python: cada lección dice cuáles son, y la última se puede terminar de las dos formas.

## Conceptos

Stockhouse funciona en tu máquina. Esa máquina tiene el Python correcto, los paquetes de las pruebas, tus notas y quizá un archivo con una contraseña. Nadie sabe cuáles de esas cosas necesita de verdad el servicio, hasta que se ejecuta sin ellas.

Una imagen obliga a responder. Solo tiene lo que pusiste en ella, y la misma imagen puede ejecutarse después en cualquier lugar. Estas son las decisiones de este proyecto:

| Decisión | Motivo | Costo |
|---|---|---|
| La base se fija por su digest, y los paquetes por sus hashes | Dos construcciones parten de las mismas piezas | Alguien debe actualizarlos a propósito |
| Los paquetes entran antes que el código | Cambian menos, así que su capa se reutiliza | Ninguno |
| El servicio se ejecuta como el usuario 10001 | Un defecto suyo no tiene los poderes de root | No puede escribir en su propia carpeta |
| `.dockerignore` rechaza todo y después lista lo que puede entrar | Un archivo que alguien cree mañana queda fuera | Una carpeta nueva del servicio debe añadirse a la lista |

## Ejemplos

Primero, dale un nombre al estado de hoy. La lección [Volver a una versión anterior](../going-back/README.es.md) vuelve a él:

```bash
git tag v0.5.0
cp ../backend-capstone-study-guide/stockhouse/0.6/.dockerignore .
cp ../backend-capstone-study-guide/stockhouse/0.6/Dockerfile .
```

Abre los dos archivos. En el `Dockerfile`, esta es la parte con las decisiones:

```text
COPY requirements/runtime.txt requirements/
RUN pip install --no-cache-dir --require-hashes --only-binary :all: -r requirements/runtime.txt

COPY alembic.ini ./
COPY migrations migrations
COPY app app

USER 10001:10001
```

La lista es `runtime.txt`, y no `dev.txt`: pytest queda fuera. Crea un archivo `.env` con una línea inventada, `PASSWORD=invented`, como alguien podría hacer un día. Después construye y mira dentro:

```bash
docker build --tag stockhouse:0.5.0 .
docker image ls stockhouse:0.5.0
docker run --rm stockhouse:0.5.0 id -u
docker run --rm stockhouse:0.5.0 ls -A
docker run --rm stockhouse:0.5.0
```

## Resultados esperados

Ejecutado en Linux con Docker. El tamaño varía con la plataforma, y la última salida está acortada:

```text
IMAGE              ID             DISK USAGE   CONTENT SIZE
stockhouse:0.5.0   4278dcb3bffe        261MB         62.6MB

10001

alembic.ini
app
migrations
requirements

RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
```

Ningún `.env`, ningún `.git`, ninguna prueba y ningún `call.py`. El último comando no es un fallo de la imagen: no lleva dirección a propósito, así que se niega a iniciar, como hacía el servicio en M00.

## Errores comunes

Instalar `dev.txt` "porque las pruebas lo necesitan": la tienda no ejecuta pruebas. Escribir la dirección en el `Dockerfile` con `ENV`: quien tiene la imagen tiene la contraseña. Borrar un secreto en una línea posterior: la capa anterior todavía lo tiene. "Nada funciona después de que creé una carpeta": no está en `.dockerignore` o no tiene `COPY`.

## Seguridad

Mira dentro de una imagen antes de dársela a alguien, porque no se puede recuperar. No ser root reduce el daño de un defecto, pero no elimina el defecto. Una base fijada también se queda con sus problemas conocidos hasta que alguien la actualice.

## Actividad guiada

Haz cada cambio por separado, predice antes de construir y deshazlo. Usa la etiqueta `stockhouse:lab`. Sin Docker, escribe las predicciones y compara.

1. Una persona del equipo cambia las tres últimas líneas `COPY` por `COPY . .`, "para que nadie olvide una carpeta". ¿Qué muestra `ls -A`? ¿Y si además sacas `.dockerignore` de la carpeta?
2. Mueve las tres líneas `COPY` encima de la instalación de los paquetes y construye. Añade un comentario a `app/rules.py` y construye otra vez. ¿Qué capas se reutilizan? Compara con el orden original.
3. Alguien pide `python:3.13-slim`, sin el digest, "para recibir las correcciones solo". ¿Qué ganas y qué pierdes?

Al final, borra `.env`, ejecuta `docker image rm stockhouse:lab` y haz el commit de los dos archivos. Conserva la imagen `stockhouse:0.5.0`. Compara con la [respuesta](../answers/README.es.md#una-imagen-para-stockhouse).

## Resumen

La imagen es la lista de lo que el servicio necesita, y nada más. Fija lo que entra, ordénalo por la frecuencia con que cambia, rechaza todo lo que no está en la lista y demuéstralo mirando dentro.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Siguiente: Todo con un comando](../everything-with-one-command/README.es.md)
