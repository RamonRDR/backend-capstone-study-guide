# Repeatable CSV Import

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Importar un archivo CSV que se pueda enviar de nuevo, con un informe de las líneas rechazadas.

**Nivel:** Mid-level · **Tiempo:** 6-9 horas · **Antes:** [Reintentos seguros](../../modules/m04/safe-retries/README.es.md), [Probar con PostgreSQL](../../modules/m06/testing-with-postgresql/README.es.md)

## Contexto

Cuando el sistema se detiene, la tienda anota en papel, y después alguien escribe todo de nuevo. Marina encontró un camino más corto: "La persona de contabilidad hace una hoja de cálculo con todos los papeles. ¿El sistema puede leerla? La última vez, con el programa anterior, se cayó internet a la mitad. Enviamos el archivo otra vez, y la mitad de las compras quedó duplicada. Y por favor, no rechaces 200 líneas porque 3 están mal. Dime cuáles son las 3."

Hay tres problemas en ese mensaje: una petición repetida, un trabajo que se detiene a la mitad y un archivo escrito por una persona. Ya conoces una clave para una petición, de [Reintentos seguros](../../modules/m04/safe-retries/README.es.md). Un archivo no es una sola petición.

## Requisitos

1. `POST /imports` recibe un archivo como cuerpo, con `Content-Type: text/csv`, en UTF-8. La primera línea es exactamente `reference,sku,warehouse,reason,quantity`. Cualquier persona que inició sesión puede usarlo.

2. Cada línea sigue las reglas de `POST /movements`, también la del gerente para una corrección, y se convierte en un movimiento con su autor. Las líneas se registran en el orden del archivo. La `reference`, de 1 a 40 caracteres, es el número del papel.

3. Una `reference` cambia las existencias una vez, sin importar quién la envíe ni cuántas veces, en el mismo archivo o en otro, también cuando dos archivos iguales llegan juntos. La misma `reference` con otros valores se rechaza como `/problems/key-reused`.

4. Una línea equivocada nunca detiene las demás. La respuesta es 200 con `accepted`, `repeated` y `refused`. Los dos primeros son números. El último es una lista con `line`, `reference`, `type` y `detail`. El encabezado es la línea 1, las líneas vacías se saltan y se cuentan, `type` es el de los rechazos de siempre, y para un valor inválido `detail` nombra la columna.

5. Una línea rechazada puede corregirse y enviarse otra vez con la misma `reference`.

6. La `quantity` tiene solo dígitos, con un signo menos opcional. El número de columnas debe ser correcto. Ningún valor tiene un salto de línea, así que una línea rota, como una con una comilla olvidada, se rechaza solo a sí misma. La marca invisible que algunas hojas de cálculo escriben al principio y los saltos de línea de Windows se aceptan.

7. El archivo completo se rechaza, y nada se registra, cuando tiene otro encabezado u otra codificación (422, `/problems/invalid-request`), más de 256 KiB o más de 500 líneas con datos (413, `/problems/too-large`). Las demás operaciones conservan su límite de 16 KiB.

8. Tus pruebas están en `tests/test_imports.py`. Un registro de decisión compara "todo o nada" con "línea por línea". Actualiza `tests/test_layers.py`, `tests/test_access.py` y `contract.json`.

## Inicio

En una terminal con el entorno y las dos variables de tu Stockhouse, desde la carpeta de la guía:

```bash
python practice/exercise.py start m09/repeatable-csv-import ../repeatable-csv-import
cd ../repeatable-csv-import
git init
git add -A
git commit -m "chore: start the project"
```

Para probarlo a mano, da al proyecto un esquema propio, como hiciste con `lab` en [Reglas en la base de datos](../../modules/m03/rules-in-the-database/README.es.md), para que sus migraciones nunca lleguen a los datos de tu `my-stockhouse`. En Bash:

```bash
python tools/sql.py "CREATE SCHEMA imports"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dimports"
python -m alembic upgrade head
python -m app.seed
```

En PowerShell, la segunda línea es `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dimports"`. Copia `call.py` de tu `my-stockhouse` para enviar peticiones. Cuando quieras comprobar tu trabajo, vuelve a la carpeta de la guía:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/repeatable-csv-import ../repeatable-csv-import
```

La carpeta tiene un archivo pequeño con dos líneas equivocadas, [monday.csv](../../practice/m09/repeatable-csv-import/start/monday.csv). `call.py` solo envía JSON, así que guarda esto como `send_file.py` a su lado y usa `python send_file.py ana monday.csv`:

```python
"""Send a CSV file as one of the sample people: python send_file.py ana monday.csv"""
import sys
import urllib.error
import urllib.request
from pathlib import Path

from call import log_in

request = urllib.request.Request("http://127.0.0.1:8000/imports", Path(sys.argv[2]).read_bytes(), method="POST")
request.add_header("Content-Type", "text/csv")
request.add_header("Authorization", "Bearer " + log_in(sys.argv[1]))
try:
    with urllib.request.urlopen(request) as response:
        print(response.status, response.read().decode())
except urllib.error.HTTPError as error:
    print(error.code, error.read().decode())
```

En FastAPI, un parámetro del tipo `bytes` con `Body(media_type="text/csv")` recibe el cuerpo tal como llegó.

## Qué ve el verificador

Envía archivos buenos, repetidos, más largos, corregidos y rotos, y compara el informe y los saldos. Para dos archivos iguales a la vez, retiene la fila del saldo hasta que los dos esperan, así que siempre están juntos en la mitad de su trabajo. Después ejecuta tus pruebas, las de las capas y las de los límites.

No ve qué ocurre cuando la conexión se cae a la mitad: debes razonarlo, o detener el servicio durante un archivo largo y mirar la tabla. Tampoco lee tu registro de decisión. Usa la rúbrica antes de la [solución](solution/README.es.md).

## Rúbrica

| Punto | 0: falta | 1: con huecos | 2: sólido |
|---|---|---|---|
| Repetición | Se compara el hash del archivo | Cada línea tiene una identidad, que se busca antes de la inserción | La tabla decide, en la transacción del movimiento |
| Decisión | "Línea por línea, porque Marina lo pidió" | Las dos formas, sin lo que bloquea cada una | Qué queda después de un fallo en cada forma, y qué bloqueos duran cuánto |
| Informe | Un número de errores | Líneas y motivos con palabras técnicas | Quien hizo la hoja puede corregirla sin ayuda |
| Separación | La ruta lee, decide y escribe | Las partes están separadas, y una regla se copió | El archivo, la regla y la base de datos están separados, y el movimiento tiene un solo camino |

## Extensiones

1. Marina quiere ver el informe **antes** de registrar nada. Añade un ensayo. ¿Qué no puede prometer?
2. Un día el archivo tiene 50.000 líneas. ¿Qué se rompe primero, y qué cambias?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Expiring Reservations](../expiring-reservations/README.es.md) · [Siguiente: Table Change without Data Loss](../table-change-without-data-loss/README.es.md)
