# Prueba en una máquina limpia

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Seguir tus propias instrucciones en una carpeta vacía y corregir cada paso que falta

## Prerrequisitos

[Volver a una versión anterior](../going-back/README.es.md), con la base de datos de vuelta en 0004, `0005_lab.py` borrado y todo en commits. Docker es opcional aquí: elige el camino que prometerá el README de tu proyecto.

## Conceptos

"En mi máquina funciona" es verdad, y ese es el problema. Durante siete módulos, tu máquina recibió variables, paquetes, una base de datos con datos y pequeños arreglos que ya no recuerdas. Cada uno puede esconder un paso que falta en tus instrucciones:

| Qué lo esconde | Cómo quitarlo |
|---|---|
| Archivos que nunca entraron en un commit | Un clon, no una copia de la carpeta |
| Variables de la terminal | Una terminal nueva |
| El entorno activo, con sus paquetes | Un `.venv` nuevo, o solo la imagen |
| Tablas y personas que ya existen | Una base de datos vacía |
| Lo que sabes | Hacer solo lo que está escrito |

El último es el más difícil. Cuando tu mano haga algo que la página no dice, detente: ese es el hallazgo. Una segunda máquina de verdad, u otra persona, es una prueba más fuerte. Esta cuesta diez minutos, y puedes repetirla antes de cada entrega.

## Ejemplos

Este es un primer `README.md`, corto y equivocado de una forma normal:

```markdown
# Stockhouse

The stock of a company with more than one warehouse. Lumen Supplies and its people are invented.

    docker compose up --build --detach --wait

Open http://127.0.0.1:8000/docs and log in as marina, with the password practice-only.
```

Entró en un commit y se siguió en una terminal nueva, en un clon. El proyecto recibió su propio nombre en un `.env`, como en [Todo con un comando](../everything-with-one-command/README.es.md):

```text
COMPOSE_PROJECT_NAME=stockhouse-clean
STOCKHOUSE_VERSION=clean
```

## Resultados esperados

Todo inició, y entonces el login rechazó. Esto se ejecutó en Linux con Docker, y `call.py` hizo la petición:

```text
 Container stockhouse-clean-api-1 Healthy
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"The user or the password is wrong."}
```

El paso que falta es `docker compose run --rm api python -m app.seed`. En la máquina de quien escribió, marina existía desde M05, así que la página parecía correcta. Sin el nombre en `.env`, el clon habría usado el mismo volumen que `my-stockhouse`, con marina incluida, y la prueba habría pasado. Una copia limpia con una base de datos antigua no está limpia.

## Errores comunes

Copiar la carpeta en lugar de clonar: los archivos sin commit vienen también. Arreglar el clon: el arreglo se pierde con él, así que escríbelo en el proyecto y clona otra vez. Escribir "configura el entorno": un paso dice qué escribir y qué aparece. Probar solo hasta la primera pantalla: llega hasta la primera respuesta útil.

## Seguridad

El README tiene la contraseña pública a propósito. Di al lado que es para la práctica y que los puertos están abiertos solo a esta máquina. Antes de cada `down --volumes`, lee en qué carpeta estás: la copia limpia y tu proyecto tienen el mismo comando.

## Actividad guiada

1. Escribe tu `README.md`: qué es en dos frases, qué debe estar instalado, cómo iniciar, cómo ver la primera respuesta útil, cómo ejecutar las pruebas y cómo detenerlo. Escríbelo de memoria y haz el commit.
2. Detén tu servicio, para liberar el puerto 8000, y también tu base de datos si usas Docker: `docker compose stop`. Abre una **terminal nueva** en la carpeta superior:

```bash
git clone my-stockhouse stockhouse-clean
cd stockhouse-clean
```

Con Docker, crea el `.env` del ejemplo. Sin él, crea una base de datos vacía como administrador, con `CREATE DATABASE stockhouse_clean OWNER stockhouse;`, y usa su nombre en la dirección.

3. Sigue solo lo que está escrito. Por cada parada, rellena una línea: paso, qué esperaba, qué pasó, qué faltaba. Corrige el README en `my-stockhouse`, haz el commit, borra el clon con su base de datos y empieza de nuevo hasta que no haya paradas.
4. Con la copia limpia activa y sus datos de ejemplo cargados, comprueba el hito desde fuera. Después elimina la copia y, en `my-stockhouse`, con tu propia base de datos iniciada, ejecuta el resto. El verificador registra un producto llamado `CHECK-` y un código aleatorio cada vez:

```bash
python ../backend-capstone-study-guide/practice/check.py 0.6
```

```bash
python -m pytest -q
python tools/judge.py
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.6/app app
```

5. Actualiza la tabla de `docs/testing.md` con lo que demuestra este módulo. Si todo está en verde, crea la etiqueta. Publicarla es elección tuya, y nada aquí lo necesita:

```bash
python tools/version.py v0.6.0
git tag -a v0.6.0 -m "Stockhouse 0.6.0"
```

Compara con la [respuesta](../answers/README.es.md#prueba-en-una-máquina-limpia).

## Resumen

Las instrucciones son código que se ejecuta en una persona, y también necesitan una prueba. Un clon, una terminal nueva y una base de datos vacía muestran lo que tu máquina estaba escondiendo. Tu Stockhouse está ahora en el hito 0.6.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Volver a una versión anterior](../going-back/README.es.md)
