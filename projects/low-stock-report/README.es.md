# Low Stock Report

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Responder qué productos hay que comprar, con una consulta y un informe comprobados a mano.

**Nivel:** Junior · **Tiempo:** 4-6 horas · **Antes:** [Listas e informes](../../modules/m04/lists-and-reports/README.es.md), [Probar con PostgreSQL](../../modules/m06/testing-with-postgresql/README.es.md)

## Contexto

Marina pidió gráficos, y en M01 admitió que la pregunta que hay detrás es "¿qué compro?". Ahora es precisa: "Cada lunes abro la lista de productos y busco números pequeños. Pero 5 lámparas es un desastre, y 5 escaleras es mucho. Quiero decir cuántas unidades mantener de cada producto y ver solo los que están por debajo, con cuántas faltan."

Un colega dejó una primera consulta, [what-to-buy.sql](../../practice/m09/low-stock-report/start/queries/what-to-buy.sql), con defectos a propósito. Se ejecuta sin error y da números equivocados. En un informe, ese es el tipo de defecto más peligroso: alguien compra con él. Por eso este proyecto empieza en papel, y el código viene después.

## Requisitos

1. Antes de cualquier código, completa las dos últimas columnas a mano. Las unidades disponibles son las de los dos almacenes juntos, menos lo que está apartado y todavía abierto.

| Producto | Norte | Sur | Reservas abiertas | Reservas liberadas | Mínimo | Disponible | Faltan |
|---|---:|---:|---|---|---:|---|---|
| `PLUG-3` | 4 | 3 | 2 | | 10 | | |
| `FUSE-16` | nunca | nunca | | | 6 | | |
| `TAPE-5` | 8 | nunca | 2 y 1 | 3 | 5 | | |
| `BULB-9` | 10 | nunca | 4 | | 0 | | |
| `CLAMP-2` | 5 | 5 | 1 y 2 | | 8 | | |

2. Un producto está en el informe cuando sus unidades disponibles son **menos** que su mínimo. Igual ya es suficiente. "Nunca" significa que allí no hubo ningún movimiento, y un producto así también está en el informe cuando tiene un mínimo.

3. Una migración después de `0004` añade `products.minimum`, un número entero que nunca es negativo. Los productos de hoy reciben 0, que significa "sin aviso", y la versión 1.0 todavía puede registrar productos después de la migración.

4. `PUT /products/{sku}/minimum` recibe `minimum`, de 0 a 1000000, y responde 200 con `sku` y `minimum`. Solo un gerente puede usarlo. Un producto desconocido recibe 404.

5. `GET /reports/low-stock` responde `items` y `next`, con `after` y `limit` como en `GET /products`, en el orden de los códigos. Cada elemento tiene `sku`, `name`, `available`, `minimum` y `missing`. Cualquier persona que inició sesión puede leerlo.

6. Repara `queries/what-to-buy.sql`. Da las mismas líneas, con las columnas `sku`, `available`, `minimum` y `missing`. `GET /products` no cambia.

7. Tus pruebas en `tests/test_low_stock.py` comparan la ruta y la consulta con tu tabla. Toda la suite pasa, después de que actualices `contract.json` y el recuento en `tests/test_access.py`.

## Inicio

En una terminal con el entorno y las dos variables de tu Stockhouse, desde la carpeta de la guía:

```bash
python practice/exercise.py start m09/low-stock-report ../low-stock-report
cd ../low-stock-report
git init
git add -A
git commit -m "chore: start the project"
```

Para probarlo a mano, da al proyecto un esquema propio, como hiciste con `lab` en [Reglas en la base de datos](../../modules/m03/rules-in-the-database/README.es.md), para que sus migraciones nunca lleguen a los datos de tu `my-stockhouse`. En Bash:

```bash
python tools/sql.py "CREATE SCHEMA report"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dreport"
python -m alembic upgrade head
python -m app.seed
```

En PowerShell, la segunda línea es `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dreport"`. Copia `call.py` de tu `my-stockhouse` para enviar peticiones. Cuando quieras comprobar tu trabajo, vuelve a la carpeta de la guía:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/low-stock-report ../low-stock-report
```

Haz primero el requisito 1. Después escribe la migración, carga los cinco productos y ejecuta la consulta del colega. Antes de repararla, explica cada número equivocado en papel.

## Qué ve el verificador

Registra los cinco productos por tu API y compara el informe y la consulta con la tabla correcta. Comprueba las páginas, quién puede cambiar el mínimo, los valores rechazados, los productos antiguos y una inserción al estilo de la versión 1.0. Después ejecuta `tests/test_low_stock.py` dos veces: con tu trabajo y con la consulta del colega de vuelta, lo que tus pruebas deben detectar.

No ve si llenaste la tabla antes del código, ni si la misma suma está escrita en dos lugares de `app/catalog.py`. Tampoco puede decir si Marina entiende la palabra "faltan". Usa la rúbrica antes de abrir la [solución](solution/README.es.md).

## Rúbrica

| Punto | 0: falta | 1: con huecos | 2: sólido |
|---|---|---|---|
| Números a mano | Se copiaron de la salida del código | Se llenaron, sin los casos raros | Llenados antes, y cada número equivocado del colega está explicado |
| La consulta | Une las tres tablas y suma | Es correcta, y nadie sabe por qué | Cada tabla se suma sola, y un comentario dice por qué |
| Una definición de "disponible" | Cada lugar tiene la suya | El informe copia la de la lista | La lista y el informe usan la misma expresión |
| Migración | Solo para una base de datos vacía | Los productos antiguos funcionan, y 1.0 deja de escribir | Los productos antiguos y la versión anterior funcionan, y se probó |

## Extensiones

1. Marina quiere lo más urgente primero. ¿Qué es "urgente": el mayor `missing` o la mayor parte del mínimo? ¿Qué pasa con `after`?
2. El total está bien, y Norte no tiene ninguna, porque todas las unidades están en Sur. ¿Es una compra? ¿Qué otro informe se esconde ahí?
3. Sugiere un mínimo a partir de las ventas de los últimos 30 días. ¿Qué haría mentir a ese número?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Supplier Registry](../supplier-registry/README.es.md) · [Siguiente: Defect from an Issue](../defect-from-an-issue/README.es.md)
