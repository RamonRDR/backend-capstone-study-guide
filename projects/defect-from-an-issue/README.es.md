# Defect from an Issue

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Corregir un defecto a partir solo de la issue de un usuario y dejar una prueba de regresión.

**Nivel:** Junior · **Tiempo:** 2-3 horas · **Antes:** [De una issue a la corrección](../../modules/m08/from-issue-to-fix/README.es.md)

## Contexto

Bruno vende en el almacén Sur. Esta mañana abrió una issue:

```text
#31 The system eats our switches. URGENT

We have 8 switches in South, I counted them twice. The screen says 8 and
only 3 available. Nobody in South set anything aside, we do not even have
a paper for it. A customer wanted 6, so I said no and they went away.

Then Ana told me to try anyway. I sold the 8 at once AND IT WORKED. So the
sale does not look at what is set aside any more, and anyone can sell units
that are promised to someone. Please stop the sales until this is repaired!

After that the screen said MINUS 5 available. Minus five switches??

In North the numbers are always right.
```

Marina pregunta dos cosas: "¿Tengo que detener las ventas ahora?" y "¿Qué les digo a los clientes que se fueron?". No hay ninguna otra información. Toda la suite del proyecto pasa.

## Requisitos

1. Antes de abrir el código, escribe en un archivo `issue-31.md` lo que Bruno vio, lo que supuso y lo que todavía te gustaría preguntarle.
2. Repite el fallo en un esquema tuyo, con el menor número de peticiones. La issue omite un hecho que necesitas. Anótalo cuando lo encuentres.
3. Añade una prueba de regresión a `tests/test_catalog.py`. Falla con el código del inicio, por el motivo de la issue, y pasa con la reparación.
4. Repara la causa, con el menor cambio. En cada almacén, lo que la pantalla muestra como disponible es exactamente lo que acepta una venta, hasta la última unidad.
5. Decide si el defecto dejó filas equivocadas, y demuestra tu respuesta con una consulta.
6. Termina `issue-31.md` con el texto del pull request, una respuesta a Bruno y una a Marina, cada una con cuatro frases como máximo.

## Inicio

En una terminal con el entorno y las dos variables de tu Stockhouse, desde la carpeta de la guía:

```bash
python practice/exercise.py start m09/defect-from-an-issue ../defect-from-an-issue
cd ../defect-from-an-issue
git init
git add -A
git commit -m "chore: start the project"
```

Para probarlo a mano, da al proyecto un esquema propio, como hiciste con `lab` en [Reglas en la base de datos](../../modules/m03/rules-in-the-database/README.es.md), para que sus migraciones nunca lleguen a los datos de tu `my-stockhouse`. En Bash:

```bash
python tools/sql.py "CREATE SCHEMA issue31"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dissue31"
python -m alembic upgrade head
python -m app.seed
```

En PowerShell, la segunda línea es `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dissue31"`. Copia `call.py` de tu `my-stockhouse` para enviar peticiones. Cuando quieras comprobar tu trabajo, vuelve a la carpeta de la guía:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/defect-from-an-issue ../defect-from-an-issue
```

Varios archivos de `app/` empiezan con una línea que dice que el proyecto tiene un defecto a propósito. La línea está ahí por seguridad y no es una pista. No compares la carpeta con el hito: en un trabajo real no hay una copia correcta que consultar.

## Qué ve el verificador

Compara la pantalla con la venta en los dos almacenes, con reservas en uno, en el otro y en los dos, y con un producto que nunca llegó a Sur. Después ejecuta `tests/test_catalog.py` con tu reparación, y una vez más con el defecto de vuelta. En la segunda ejecución, algo debe fallar.

No lee `issue-31.md`, y ese archivo es la mitad del trabajo. Pide a alguien que no programa que lea tu respuesta a Bruno. Después usa la rúbrica, y solo entonces la [solución](solution/README.es.md).

## Rúbrica

| Punto | 0: falta | 1: con huecos | 2: sólido |
|---|---|---|---|
| Lectura | La suposición se convirtió en la tarea | Hechos y suposiciones separados después de la reparación | Separados antes, con el hecho que falta por escrito |
| Prueba | Se escribió después de la reparación | Falla, con unidades en un solo almacén | Falla por el motivo de la issue, con unidades y reservas en los dos |
| Reparación | Oculta el número negativo | Corrige la causa y trae otros cambios | Solo la causa, en un lugar |
| Respuestas | "Está arreglado" | Correctas, con palabras técnicas | Bruno sabe en qué puede confiar ahora, y Marina tiene una decisión sobre las ventas |

## Extensiones

1. La suite tenía 204 pruebas, y ninguna lo detectó. ¿Por qué? Busca la que más se acercó.
2. Dos consultas calculan "disponible": una para la pantalla y otra para la venta. ¿Cómo evitarías que vuelvan a discrepar?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Low Stock Report](../low-stock-report/README.es.md) · [Siguiente: Expiring Reservations](../expiring-reservations/README.es.md)
