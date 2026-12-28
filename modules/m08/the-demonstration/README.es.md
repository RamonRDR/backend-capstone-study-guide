# La demostración

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Mostrar el servicio en diez minutos, con un fallo planificado y su explicación

## Prerrequisitos

[Documentación para la próxima persona](../documentation-for-the-next-person/README.es.md), con el servicio activo con la dirección correcta. La demostración usa la base de datos de práctica y empieza por vaciarla.

## Conceptos

Marina no quiere ver tu código. Quiere saber si lo de las 12 lámparas puede volver a pasar. Una demostración que visita todas las rutas responde a una pregunta que nadie hizo. Así que empieza por sus frases y elige las pocas acciones que las responden.

- **Diez minutos**, con una idea en cada uno. Lo que no cabe queda para las preguntas.
- **Un fallo planificado.** Marina pidió un sistema que "nunca falle", y acordaron otra cosa: se detiene sin perder nada y vuelve. Mostrarlo es más honesto que prometerlo.
- **Un plan B** para el fallo que no planificaste.

El costo es el ensayo. Sin él, descubres delante de todos que un comando tenía un error.

## Ejemplos

Escribir bajo presión sale mal, así que los comandos van a un archivo. Primero, deja que `send` repita una petición con una clave. En `call.py`, añade el último argumento y las dos líneas debajo de la de `Authorization`:

```python
def send(method, path, body=None, token=None, key=None):

    # below the lines of the token
    if key:
        request.add_header("Idempotency-Key", key)
```

Después crea `demonstrate.py`, a su lado:

```python
"""The demonstration of Stockhouse, one step for each Enter. Say the sentence before you press it."""
import uuid

from call import log_in, send

NORTH = {"sku": "LAMP-E27", "warehouse": "NORTH"}
SALE, CORRECTION = NORTH | {"reason": "sale"}, NORTH | {"reason": "correction", "quantity": -1}
HISTORY = "/products/LAMP-E27/movements?limit=3"
ana, marina, key = log_in("ana"), log_in("marina"), uuid.uuid4().hex
STEPS = [
    ("How many lamps are in each place?", ana, "/products/LAMP-E27/balances", None),
    ("Ana sells 10", ana, "/movements", SALE | {"quantity": 10}),
    ("Why is the number 15?", marina, HISTORY, None),
    ("Ana sets 10 aside", ana, "/reservations", NORTH | {"quantity": 10, "reference": "ORDER-7"}),
    ("Ana tries to sell 6", ana, "/movements", SALE | {"quantity": 6}),
    ("Ana tries to correct", ana, "/movements", CORRECTION),
    ("Marina corrects", marina, "/movements", CORRECTION),
    ("STOP THE DATABASE. Ana sells 1", ana, "/movements", SALE | {"quantity": 1}, key),
    ("START THE DATABASE. The same sale", ana, "/movements", SALE | {"quantity": 1}, key),
    ("And the same sale once more", ana, "/movements", SALE | {"quantity": 1}, key),
    ("Every number has an explanation", marina, HISTORY, None),
]
for sentence, token, path, body, *repeated in STEPS:
    input(f"\n{sentence} ")
    print(*send("POST" if body else "GET", path, body, token, *repeated))
```

Empieza con los números conocidos y ensaya. El primer comando vacía la base de datos de práctica:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python demonstrate.py
```

En el paso "STOP THE DATABASE", ejecuta la primera línea en otra terminal, y la segunda en el paso siguiente:

```bash
docker compose stop database
docker compose up --detach --wait database
```

Sin Docker, detén tu PostgreSQL solo si nada más lo usa. Si algo lo usa, inicia una segunda copia del servicio con el puerto 1 en la dirección y `--port 8001`, muestra su `/ready` y di en voz alta que el regreso no se mostró.

## Resultados esperados

La parte del fallo, en Linux con PostgreSQL 17 en Docker. Nadie tocó el servicio:

```text
STOP THE DATABASE. Ana sells 1
503 {"type":"/problems/unavailable","title":"The service cannot work now","status":503,"detail":"Nothing was changed. Try again later."} ca7cb5838cd37bea

START THE DATABASE. The same sale
201 {"id":10,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":13} e729c6e28bc13498

And the same sale once more
201 {"id":10,"sku":"LAMP-E27","warehouse":"NORTH","change":-1,"reason":"sale","balance":13} 5edee03fc9460a1f
```

Lo que dices: "El servicio le avisó a Ana que nada había cambiado. Cuando la base de datos volvió, ella pulsó el botón otra vez y la venta entró. Lo pulsó una vez más, por error, y sigue habiendo una sola venta". Las dos últimas respuestas tienen el mismo movimiento, 10, y números de petición distintos.

## Errores comunes

Usar los datos del último ensayo: Norte empieza con 13 lámparas, y todas las frases quedan mal. Una clave fija en el archivo: el segundo ensayo recibe la respuesta guardada del primero. Preguntar "¿alguna duda?" en el minuto 14. Arreglar algo en vivo: el público mira tu espalda durante cinco minutos. Esconder lo que falta hasta que alguien pregunte.

## Seguridad

Lo que está en la pantalla se puede fotografiar. Muestra solo datos inventados, cierra las otras ventanas y nunca abras el archivo con la configuración. `start-again.sql` borra todos los movimientos: ejecútalo solo en la base de datos de práctica y mira la dirección antes.

## Actividad guiada

1. Escribe `docs/demonstration.md`: para cada minuto, qué aprende la persona y qué paso lo muestra. Empieza con una frase para Marina sin ninguna palabra técnica. Incluye lo que no está y cuándo lo volverán a mirar.
2. Ese día, Marina solo tiene cinco minutos. ¿Qué pasos salen, y cuáles nunca?
3. Responde en dos frases como máximo cada una, sin una promesa que no puedas cumplir: "¿Entonces ahora nunca falla?", "¿Puedo ver esto en el teléfono?" y "¿Y si la computadora se rompe esta noche?"
4. Decide qué haces si el servicio no inicia ese día. Después haz la demostración ante alguien, o grábate, con un reloj. Anota el tiempo real de cada parte.

Compara con la [respuesta](../answers/README.es.md#la-demostración).

## Resumen

Responde a las preguntas del cliente, una por minuto. Ensaya desde los datos conocidos, muestra un fallo que controlas, di lo que falta y ten un plan para el fallo que no controlas.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Documentación para la próxima persona](../documentation-for-the-next-person/README.es.md) · [Siguiente: Revisión con rúbrica](../review-with-a-rubric/README.es.md)
