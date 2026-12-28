# Listas e informes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Paginar una lista que crece sin repetir ni perder elementos

## Prerrequisitos

[Reintentos seguros](../safe-retries/README.es.md), con la clave en las tres operaciones, ninguna pausa en el código y todas las pruebas pasando.

## Conceptos

El historial solo crece, así que ninguna respuesta puede contenerlo todo. Una página es una parte de la lista con una forma de pedir la siguiente. La forma habitual es contar líneas: "salta 2, dame 2", que es `OFFSET` en SQL. Mientras alguien lee la página uno, una venta añade una línea arriba. Todo baja un lugar, y la página dos repite una línea que ya se mostró. Si pudieran salir líneas de la lista, algunas se perderían.

En lugar de una cuenta, guarda una posición: "dame 2 después del movimiento 4". Las líneas nuevas arriba no cambian lo que viene después del 4. La respuesta trae `next`, y el cliente lo devuelve como `after`, sin saber qué significa.

¿Cómo sabe el servicio que hay una página siguiente? Lee una fila más de las que se pidieron. Si la fila extra existe, hay más, y no se muestra. No hace falta una segunda consulta para contarlo todo.

El precio: nadie puede saltar a la página 7, el orden debe usar algo único, y las líneas que llegan después de que empezaste no están en tus páginas.

## Ejemplos

Primero mira el problema en SQL, con una venta entre dos páginas del historial de la lámpara. Después de empezar otra vez, su `product_id` es 1:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/sql.py "SELECT id, change, reason FROM movements WHERE product_id = 1 ORDER BY id DESC LIMIT 2"
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=1
python tools/sql.py "SELECT id, change, reason FROM movements WHERE product_id = 1 ORDER BY id DESC LIMIT 2 OFFSET 2"
python tools/sql.py "SELECT id, change, reason FROM movements WHERE product_id = 1 AND id < 4 ORDER BY id DESC LIMIT 2"
```

Tu `app/catalog.py` lo hace por posición desde [Registrar movimientos](../recording-movements/README.es.md). Lee otra vez las dos partes:

```python
def page(rows: list, limit: int, position: str) -> dict:
    """Read one row more than asked: when it exists, there is a next page."""
    items = [dict(row._mapping) for row in rows[:limit]]
    return {"items": items, "next": items[-1][position] if len(rows) > limit else None}

# In list_movements:
        if after is not None:
            query = query.where(Movement.id < after)
        return page(session.execute(query.order_by(Movement.id.desc()).limit(limit + 1)).all(), limit, "id")
```

Después pregunta al servicio, con las comillas, porque `&` tiene un significado en los dos shells:

```bash
python tools/call.py GET "/products/LAMP-E27/movements?limit=2"
python tools/call.py GET "/products/LAMP-E27/movements?limit=2&after=5"
```

`GET /products` usa la misma función, en el orden de los códigos. Es la lista que Marina necesita para decidir qué comprar. Aparta 60 cables y léela:

```bash
python tools/call.py POST /reservations sku=CABLE-10 warehouse=NORTH quantity=60 reference=ORDER-8
python tools/call.py GET /products
```

## Resultados esperados

La primera página, y después la segunda por cuenta y por posición. Ejecutado en Linux con PostgreSQL 17 en Docker:

```text
id  change  reason
5   -20     sale
4   20      purchase
(2 rows)
id  change  reason
4   20      purchase
3   -3      correction
(2 rows)
id  change  reason
3   -3      correction
2   -12     sale
(2 rows)
```

Por cuenta, la compra de 20 aparece dos veces, y quien sume las páginas obtiene un total equivocado. El servicio responde la venta nueva y el movimiento 5 en su primera página, con `"next":5`, y los movimientos 4 y 3 en la segunda.

La lista para Marina, con las líneas separadas aquí para leer mejor:

```text
200 {"items":[
{"sku":"CABLE-10","name":"Cable, 10 metres","quantity":65,"available":5},
{"sku":"LAMP-E27","name":"LED lamp E27","quantity":24,"available":24},
{"sku":"SWITCH-1","name":"Single switch","quantity":0,"available":0}],"next":null}
```

El estante está lleno de cables, y solo se pueden vender 5. El interruptor aparece con 0, porque un producto que se acabó es justo el que hay que comprar. Esta lista reemplaza los gráficos que dejaste fuera en M01.

## Errores comunes

Usar la fecha como posición: los dos movimientos de una transferencia tienen la misma, así que una página que termina entre ellos pierde el segundo. Una lista sin límite "porque hay pocos productos": funciona hasta el día en que no. Responder a un producto desconocido con una lista vacía: el cliente cree que el producto existe y nunca se movió.

## Seguridad

`limit` se detiene en 100 porque lo elige el cliente. Sin un máximo, una petición podría pedir todo el historial y ocupar la base de datos. El valor de `after` también viene de fuera, así que va como parámetro, igual que todos los demás.

## Actividad guiada

1. Después de empezar otra vez, la lámpara tiene 5 movimientos. Sin ejecutar, escribe cuántas peticiones necesita un cliente para leerlos todos con `limit` 2, con 5 y con 6. ¿Cuáles cambiarían si el servicio no leyera la fila extra?
2. Copia `tests/test_catalog.py` del hito. En las dos listas de `catalog.py`, cambia `limit + 1` por `limit`, ejecuta el archivo, explica qué pierde un cliente y deshazlo.
3. Envía la lista de arriba a Marina en dos frases: qué comprar primero y qué no dice la lista.
4. Cierra el hito. Cambia la versión en `app/__init__.py` a `0.3.0`, lleva los ejemplos de R4, R5 y Q2 y las listas a `docs/acceptance.md` y `docs/api.md`, reinicia el servicio y ejecuta:

```bash
python -m pytest -q
python ../backend-capstone-study-guide/practice/check.py 0.3
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.3/app app
```

Desde este hito, el verificador también registra datos en tu base de datos: los almacenes `CHECK-A` y `CHECK-B` y un producto `CHECK-...` cada vez.

Compara con la [respuesta](../answers/README.es.md#listas-e-informes). Para saber más sobre esta técnica, mira [paginación por clave](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m09/keyset-pagination/README.es.md).

## Resumen

Continúa desde una posición y no desde una cuenta, lee una fila más para saber si hay una página siguiente y pon siempre un máximo. Tu Stockhouse está ahora en el hito 0.3: todo lo que Marina pidió sobre las existencias funciona, y M05 decide quién puede hacer qué.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Reintentos seguros](../safe-retries/README.es.md)
