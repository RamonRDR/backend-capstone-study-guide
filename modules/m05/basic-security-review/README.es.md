# Revisión básica de seguridad

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Revisar el servicio con una lista corta y ordenar los hallazgos por riesgo

## Prerrequisitos

[Registrar quién lo hizo](../who-did-it/README.es.md), con Ana activa otra vez, todo en commits y el servicio activo.

## Conceptos

Cerraste los huecos que conocías. Una revisión busca los demás, y los que dejaste a propósito. No vuelve "seguro" el servicio. Dice qué está protegido, qué no lo está y qué debe ocurrir antes de que cada punto abierto se convierta en un problema.

Nadie lee una lista de cien puntos. Haz dos preguntas para cada cosa de valor: ¿qué ganaría alguien, y qué lo impide hoy? "Hoy" importa. "Vamos a poner HTTPS" no detiene a nadie.

Después ordena por riesgo, que es la probabilidad junto con la pérdida, como en el plan de M01. La probabilidad depende de dónde está el servicio. En tu máquina, nadie intenta adivinar contraseñas. En la red de la tienda, alguien puede intentarlo. Así que un punto abierto necesita un momento más que una fecha: "antes de que alguien de fuera de la tienda alcance el servicio".

## Ejemplos

Un punto de principio a fin. ¿Qué ganaría alguien al adivinar la contraseña de marina? El derecho a corregir cualquier número. ¿Qué lo impide hoy? Cada intento cuesta tiempo. ¿Cuánto? Mídelo, en tu propio servicio. Guarda esto como `guesses.py`:

```python
"""Wrong logins against your own service, and how long a small request waits meanwhile."""
import time
from concurrent.futures import ThreadPoolExecutor

from call import log_in, send

token = log_in("ana")


def guess(_):
    return send("POST", "/login", {"username": "ana", "password": "wrong"})[0]


def wait():
    start = time.perf_counter()
    send("GET", "/products?limit=1", token=token)
    return round((time.perf_counter() - start) * 1000)


print("alone:", wait(), "ms")
with ThreadPoolExecutor(60) as pool:
    start = time.perf_counter()
    answers = pool.map(guess, range(60))
    time.sleep(0.5)
    print("during the guesses:", wait(), "ms")
    print("statuses:", set(answers), "guesses per second:", round(60 / (time.perf_counter() - start)))
```

Ejecútalo con `python guesses.py`.

## Resultados esperados

En Linux, con PostgreSQL 17 en Docker y 4 núcleos que otros programas también usaban. Tus números serán otros:

```text
alone: 19 ms
during the guesses: 1910 ms
statuses: {401} guesses per second: 18
```

Dieciocho intentos por segundo es lento para quien prueba todas las palabras, pero son cerca de un millón y medio en un día, y nada los cuenta. El segundo número es peor: 60 inicios de sesión al mismo tiempo hicieron que una petición pequeña de Ana esperara cien veces más. Después de ejecutar el script dos veces, la memoria del servicio había pasado de 81 MB a un pico de 940 MB. Lo que protege la contraseña también da una forma de detener la tienda, sin conocer ninguna contraseña.

El punto en la revisión queda así: "Intentos sin límite. Hoy: cada intento es lento, y nada los cuenta. Resolver antes de que alguien de fuera de la tienda alcance el servicio".

## Errores comunes

Escribir solo lo que está bien: una revisión sin puntos abiertos no se terminó. Marcar todo como urgente: entonces nada lo es. Confiar en que nadie conoce la dirección: `/docs` muestra todas las operaciones, y la protección debe funcionar aun así. Resolver el punto interesante antes que el peligroso.

## Seguridad

Mide solo servicios que son tuyos y detente cuando tengas el número. Si el repositorio es público, una debilidad abierta de un servicio en uso real no entra en él. Aquí el servicio se ejecuta solo en tu máquina con datos inventados, así que la página puede ser completa.

## Actividad guiada

1. Escribe `docs/security.md` con dos tablas. "Protegido" tiene el riesgo, qué lo impide y la prueba que lo demuestra. "Abierto" tiene el riesgo, qué ocurre hoy y antes de qué debe resolverse. Mira al menos estos: una petición sin iniciar sesión, alguien que vende y oculta una pérdida, una copia robada de la base de datos, un token robado, el tráfico entre el cliente y el servicio, las personas de ejemplo, `/docs` y la columna `quantity` después de muchas compras grandes.
2. Ordena los abiertos por riesgo. Después imagina que mañana el servicio pasa a una computadora de la tienda, en su red. ¿Cambia el orden?
3. Cierra el hito. Borra `guesses.py`. Cambia la versión en `app/__init__.py` a `0.4.0` y la primera línea de `app/main.py` para decir qué hace el servicio ahora. Reinícialo y ejecuta:

```bash
python -m app.seed
python -m pytest -q
python ../backend-capstone-study-guide/practice/check.py 0.4
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.4/app app
```

El verificador inicia sesión como marina y ana y registra cada vez un producto llamado `CHECK-` más un código aleatorio. Compara con la [respuesta](../answers/README.es.md#revisión-básica-de-seguridad).

## Resumen

¿Qué ganaría alguien, y qué lo impide hoy? Escribe las dos respuestas, ordena por riesgo y da a cada punto abierto el momento antes del cual debe cerrarse. Tu Stockhouse está ahora en el hito 0.4.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Registrar quién lo hizo](../who-did-it/README.es.md)
