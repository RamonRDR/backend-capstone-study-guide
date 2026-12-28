# Ejecutar el primer hito

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Ejecutar Stockhouse 0.1 y diferenciar un servicio activo de uno listo

## Prerrequisitos

[Preparar el entorno](../preparing-the-environment/README.es.md), con las nueve pruebas pasando.

## Conceptos

"¿El servicio está funcionando?" son dos preguntas, y Stockhouse responde a cada una en su propia dirección:

- `GET /health` pregunta "¿estás activo?". El proceso responde por sí mismo, sin preguntar a nadie más.
- `GET /ready` pregunta "¿puedes trabajar ahora?". El servicio pregunta antes a PostgreSQL y responde 200 o 503.

La diferencia decide qué hacer. Un servicio que no está activo se debe iniciar de nuevo. Un servicio activo que no está listo se debe dejar como está, mientras alguien mira la base de datos. Reiniciarlo no traería de vuelta la base de datos.

## Ejemplos

En la carpeta `my-stockhouse`, con el entorno activo y la dirección definida, inicia el servicio:

```bash
python -m uvicorn app.main:create_app --factory
```

`--factory` indica que `create_app` es una función que construye la aplicación. La terminal queda ocupada, así que abre otra en la misma carpeta. En PowerShell, escribe `curl.exe` en lugar de `curl`:

```bash
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/ready
```

La guía también tiene un verificador. Envía peticiones a tu servicio, como hace un cliente, y nunca lee tu código. Úsalo con tu versión de cada hito:

```bash
python ../backend-capstone-study-guide/practice/check.py 0.1
```

Ahora detén la base de datos, deja el servicio en ejecución y pregunta de nuevo. Sin Docker, no detengas tu PostgreSQL. En su lugar, detén el servicio con Ctrl+C e inícialo con el puerto 1 en la dirección, donde nada escucha:

```bash
docker compose stop
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/ready
python ../backend-capstone-study-guide/practice/check.py 0.1 --database-stopped
docker compose start --wait
```

## Resultados esperados

Con la base de datos en ejecución, `/health` y `/ready` responden 200, y los cuerpos son:

```text
{"status":"ok","version":"0.1.0"}
{"status":"ready"}
```

Con la base de datos detenida, `/health` sigue respondiendo 200 con el mismo cuerpo, y `/ready` responde 503:

```text
{"status":"database unavailable"}
```

El verificador informa, en este orden:

```text
Milestone 0.1, database running: 0 problem(s).
Milestone 0.1, database stopped: 0 problem(s).
```

Después de `docker compose start`, `/ready` vuelve a responder 200, y nadie tocó el servicio. Todo esto se ejecutó en Linux con Docker. CI también detiene e inicia la base de datos en Ubuntu y Windows.

## Errores comunes

"No module named 'app'": no estás en la carpeta `my-stockhouse`. "Address already in use": otra copia está en ejecución. Detenla, o añade `--port 9000` al comando y `--url http://127.0.0.1:9000` al verificador. "No answer" del verificador: el servicio no está en ejecución en esa dirección. Leer el 503 de `/ready` como un defecto: con la base de datos detenida, es la respuesta correcta.

## Seguridad

Fíjate en lo que las respuestas no dicen: ninguna dirección, ningún usuario, ningún texto de error de PostgreSQL. Una comprobación de salud suele estar abierta a cualquiera, así que debe decir solo lo que todos pueden saber. El verificador solo acepta direcciones de tu propia máquina.

## Actividad guiada

Una persona del equipo dice: "preguntar a la base de datos en cada `/ready` es un desperdicio, así que hice que siempre responda que está listo". Pruébalo en tu copia. En `app/main.py`, cambia la línea `if is_ready(request.app.state.engine):` por `if True:` e inicia el servicio de nuevo.

1. Escribe qué dirá el verificador con la base de datos en ejecución y con ella detenida. Después ejecuta ambos.
2. Inicia la base de datos y ejecuta las pruebas del hito. ¿Cuál falla, y cómo funciona sin detener tu base de datos?
3. ¿Qué le responderías a esa persona?

Deshaz el cambio y compara con la [respuesta](../answers/README.es.md#ejecutar-el-primer-hito).

## Resumen

Activo significa que el proceso responde. Listo significa que puede trabajar ahora. Prueba los dos estados de la base de datos, porque un `/ready` incorrecto parece perfecto mientras todo va bien.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Preparar el entorno](../preparing-the-environment/README.es.md) · [Siguiente: Tu ritmo de trabajo](../working-rhythm/README.es.md)
