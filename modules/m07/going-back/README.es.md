# Volver a una versión anterior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Volver a la imagen anterior y explicar cuándo la base de datos lo hace imposible

## Prerrequisitos

[Del commit a la versión](../from-commit-to-version/README.es.md), con las imágenes `stockhouse:0.5.0` y `stockhouse:0.6.0`, la etiqueta `v0.5.0` y las dos variables de la práctica definidas. Sin Docker, la versión antigua se ejecuta desde su propia carpeta, como muestra el ejemplo.

## Conceptos

La versión nueva tiene un defecto grave, y Marina está esperando. La primera idea es "vuelve a poner la antigua". Para el código es fácil: la imagen antigua todavía existe y no cambió. La base de datos sí. Tiene las tablas nuevas y también lo que las personas registraron desde la entrega. No hay una base de datos antigua que volver a poner, solo la de ahora.

Así que hay tres caminos, y no cuestan lo mismo:

| Camino | Cuándo es posible | Qué se pierde |
|---|---|---|
| Volver solo en el código | La versión antigua entiende las tablas **y las filas** de ahora | Las funciones nuevas |
| Volver también en la base de datos, con `downgrade` | Ninguna fila usa lo que se va a quitar | Lo que la versión nueva registró en los lugares nuevos |
| Hacia adelante, con una corrección | Siempre, si hay tiempo de escribirla y probarla | Tiempo, con el defecto en la tienda |

Restaurar la copia de la base de datos hecha antes de la migración es un cuarto camino, para un desastre: pierde todas las ventas desde entonces. El mejor momento para elegir es antes de la entrega, cuando nadie está esperando.

## Ejemplos

Vuelve de 0.6 a 0.5 de verdad. Entre ellas no cambió ninguna tabla. Elige la versión e iníciala. En Bash:

```bash
export STOCKHOUSE_VERSION=0.6.0
docker compose up --detach --wait
python call.py ana POST /movements sku=CABLE-10 warehouse=NORTH reason=sale quantity=5
export STOCKHOUSE_VERSION=0.5.0
docker compose up --detach --wait
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/ready
python call.py marina GET "/products/CABLE-10/movements?limit=1"
```

En PowerShell, las dos líneas de la versión son `$env:STOCKHOUSE_VERSION = "0.6.0"` y `$env:STOCKHOUSE_VERSION = "0.5.0"`, y `curl` es `curl.exe`. No hay `--build`: volver nunca debe construir nada.

Sin Docker, vende con tu servicio de hoy, detenlo e inicia el código antiguo con la misma base de datos. Después pregunta de la misma forma:

```bash
git worktree add ../stockhouse-before v0.5.0
cd ../stockhouse-before
python -m uvicorn app.main:create_app --factory
```

## Resultados esperados

Las dos formas se ejecutaron en Linux con PostgreSQL 17 en Docker:

```text
201 {"id":8,"sku":"CABLE-10","warehouse":"NORTH","change":-5,"reason":"sale","balance":60}
{"status":"ok","version":"0.5.0"}
{"status":"ready"}
200 {"items":[{"id":8,"warehouse":"NORTH","change":-5,"reason":"sale","created_at":"2026-12-28T08:29:13.217104Z","by":"ana"}],"next":8}
```

La venta hecha con 0.6 está ahí, leída por 0.5. No se perdió nada salvo lo que trajo 0.6, lo que incluye el rechazo de la contraseña pública. Volver también se lleva las protecciones: escríbelo al lado.

## Errores comunes

Probar la vuelta por primera vez durante el problema. Construir otra vez la versión antigua: quizá ya no sea la misma. Ejecutar `downgrade` primero "para dejarlo limpio": la versión activa puede necesitar lo que quitas. Confiar solo en `/ready`: pregunta por tablas y columnas, y nunca lee tus filas.

## Seguridad

La actividad cambia la base de datos de práctica y la deja como estaba al final. En una tienda real, haz una copia de los datos antes de cualquiera de los tres caminos, porque un `UPDATE` hecho con prisa tampoco tiene vuelta.

## Actividad guiada

Imagina la versión 0.7: una reserva que nadie recoge pasa a `expired`. Elige otra vez la versión `0.6.0` e iníciala. Sin Docker, vuelve a `my-stockhouse` e inicia tu servicio de hoy. Reserva dos lámparas y guarda el `id` de la respuesta:

```bash
python call.py ana POST /reservations sku=LAMP-E27 warehouse=NORTH quantity=2 reference=ORDER-9
```

Crea la migración de 0.7, `migrations/versions/0005_lab.py`:

```python
"""lab: a reservation may expire"""
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

STATE = op.f("reservations_known_state")


def upgrade() -> None:
    op.drop_constraint(STATE, "reservations", type_="check")
    op.create_check_constraint(STATE, "reservations", "state IN ('open', 'released', 'delivered', 'expired')")


def downgrade() -> None:
    op.drop_constraint(STATE, "reservations", type_="check")
    op.create_check_constraint(STATE, "reservations", "state IN ('open', 'released', 'delivered')")
```

Aplícala y haz con SQL lo que haría la versión 0.7:

```bash
python -m alembic upgrade head
python tools/sql.py "UPDATE reservations SET state = 'expired' WHERE reference = 'ORDER-9'"
```

Ahora 0.7 tiene un defecto, y quieres volver a 0.6. Predice cada resultado y después pruébalo:

1. `docker compose down`, y después `docker compose up --detach --wait` con la imagen 0.6.0. ¿Inicia `api`? Sin Docker, ejecuta `python -m alembic upgrade head` en `stockhouse-before`, que tampoco conoce la 0005.
2. `docker compose up --detach --wait --no-deps api`, que salta `migrate`. ¿Qué dice `/ready`? ¿Qué responde `python call.py ana GET /reservations/1`, con tu `id`? ¿Y `GET /products`?
3. `python -m alembic downgrade 0004`. ¿Funciona? ¿Qué tendrías que hacer antes, y qué perdería Marina?
4. Elige uno de los tres caminos para este caso y di cómo se podría haber entregado 0.7 para que la vuelta siguiera abierta.
5. Escribe la sección "Volver" en `docs/delivery.md`: de qué versión a cuál, si es posible y con qué comando.

Para limpiar, primero termina el punto 3 como muestra la respuesta y solo entonces borra `0005_lab.py`. Elimina la otra carpeta con `git worktree remove ../stockhouse-before`, si la creaste, y quita `STOCKHOUSE_VERSION` de la terminal: `unset STOCKHOUSE_VERSION` en Bash, `Remove-Item Env:STOCKHOUSE_VERSION` en PowerShell. Compara con la [respuesta](../answers/README.es.md#volver-a-una-versión-anterior).

## Resumen

El código vuelve en segundos, y los datos no. La vuelta está abierta mientras la versión antigua entiende las tablas y las filas de ahora. Decídelo, pruébalo y escríbelo antes de la entrega.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Del commit a la versión](../from-commit-to-version/README.es.md) · [Siguiente: Prueba en una máquina limpia](../a-clean-machine/README.es.md)
