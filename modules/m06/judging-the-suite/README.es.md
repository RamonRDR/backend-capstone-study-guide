# Evaluar la suite

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Plantar defectos en Stockhouse y descubrir cuáles no detectan las pruebas

## Prerrequisitos

[Probar migraciones](../testing-migrations/README.es.md), con todo en commits, incluida la reparación de `migrations/env.py`.

## Conceptos

Una suite en verde tiene dos explicaciones: el servicio está bien, o las pruebas no miran. Durante este módulo separaste las dos a mano: rompiste el código, ejecutaste las pruebas y deshiciste el cambio. Un programa puede hacerlo por ti, con una lista de defectos que tú eliges.

`tools/judge.py` copia el proyecto a una carpeta temporal, planta un defecto, ejecuta la suite en un esquema propio y escribe **caught** (detectado) o **MISSED** (no detectado). La lista, `tools/defects.json`, tiene doce. Cada uno es un error que una persona podría cometer de verdad, tomado de los riesgos de `docs/testing.md`. Un defecto no detectado no es un problema del servicio. Es un agujero en la red.

El costo es el tiempo, una ejecución de la suite por cada defecto, y la elección. Doce de doce no significa "sin defectos". Significa que esos doce no pueden volver en silencio.

## Ejemplos

Trae el juez y su lista, y ejecútalo:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tools/judge.py tools/
cp ../backend-capstone-study-guide/stockhouse/0.5/tools/defects.json tools/
python tools/judge.py
```

Escribe unos cinco defectos y luego deja de escribir. Si no aparece nada nuevo durante dos minutos, presiona Ctrl+C; un error largo es normal aquí. El sexto defecto es "the page repeats a movement": cada página empieza con la última línea de la anterior. Mira `read_pages`, en `tests/test_catalog.py`. Tiene `while True`, y con ese defecto la última página nunca llega. Una prueba que nunca termina no es una prueba que falla, así que dale un límite:

```python
def read_pages(shop, path, limit, between=lambda: None):
    seen, after = [], None
    for _ in range(20):  # with a defect, the pages may never end
        page = shop.get(path, params={"limit": limit} | ({"after": after} if after else {})).json()
        seen += page["items"]
        after = page["next"]
        if after is None:
            return seen
        between()
    raise AssertionError("the pages do not end")
```

Juzga solo ese defecto, por una parte de su nombre, y después todos:

```bash
python tools/judge.py "the page"
python tools/judge.py
```

## Resultados esperados

Ejecutado en Linux con PostgreSQL 17 en Docker, en 56 s con cuatro núcleos. Esta es la primera mitad; los otros seis se detectaron:

```text
caught  the balance is read without a lock
        FAILED tests/test_simultaneous.py::test_a_request_waits_and_then_sees_the_new_balance[/movements-body0]
caught  transfers lock in the order of the request
        FAILED tests/test_stock.py::test_opposite_transfers_do_not_block_each_other
MISSED  the state of a reservation is read without a lock
caught  units set aside can be sold
        FAILED tests/test_rules.py::test_the_refusal_says_how_many_are_available[25-20--10-5]
MISSED  a closed reservation still reduces the list
caught  the page repeats a movement
        FAILED tests/test_catalog.py::test_pages_give_each_item_once[1]
10 of 12 defects caught.
```

El contrato que olvida un rechazo y la migración que pierde correcciones tampoco los detectaría la suite de 0.4. Cerraste esos dos agujeros en las últimas lecciones.

## Errores comunes

Elegir defectos que sabes que las pruebas detectan: el número queda bonito y no enseña nada. Contar una caída como detectado: un defecto que rompe un import no demuestra nada sobre tus comprobaciones, así que lee qué prueba falló. Cambiar el servicio para complacer al juez: cuando un defecto escapa, lo que cambia es la prueba. Ejecutar el juez cada vez que guardas: úsalo cuando cambie la suite o antes de una entrega.

## Seguridad

El juez nunca cambia tus archivos: los defectos solo existen en las copias, que él borra. Sus esquemas se llaman `stockhouse_judge_` y un número. Si lo interrumpes y queda alguno, la próxima ejecución lo elimina. Nunca copies una línea de `defects.json` al servicio.

## Actividad guiada

1. "The state of a reservation is read without a lock" se le escapa a `test_a_reservation_is_delivered_once_by_twenty_requests`, en `tests/test_stock.py`, que se escribió justo para eso. Sigue la segunda entrega con los números de la prueba y descubre quién la rechaza. Cambia los números, no el servicio.
2. "A closed reservation still reduces the list" no tiene ninguna prueba. Escríbela en `tests/test_catalog.py`, para una reserva liberada y una entregada, con `GET /products`.
3. Ejecuta el juez hasta que diga 12 de 12 y haz el commit. Después termina el hito. Estos archivos juntan todas las pruebas simultáneas y añaden una prueba del costo de una contraseña:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_simultaneous.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_stock.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_access.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/tests/test_catalog.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.5/app/main.py app/
```

En `app/__init__.py`, cambia la versión a `0.5.0`. Predice qué prueba falla ahora y repárala. Actualiza los archivos nombrados en `docs/testing.md`. Con el servicio reiniciado, migrado y con los datos de ejemplo, ejecuta la comprobación final. Entra como marina y ana, y registra un producto `CHECK-` cada vez:

```bash
python -m pytest -q
python tools/judge.py
python ../backend-capstone-study-guide/practice/check.py 0.5
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.5/tests tests
```

4. Ve un paso más allá del hito. Alguien borra `warehouse_id=warehouse` de `reserved_units`, en `app/stock.py`. ¿Qué notaría Marina? No cambies el servicio. Añade el defecto a `tools/defects.json`, mira qué dice el juez y solo entonces escribe la prueba.

Compara con la [respuesta](../answers/README.es.md#evaluar-la-suite). Para la idea en general, mira [evaluar la suite con defectos plantados](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m07/planted-defects/README.es.md).

## Resumen

Las pruebas juzgan el código, y los defectos plantados juzgan las pruebas. Cuando un defecto real se escape, primero añádelo a la lista, mira que nadie lo detecta y después escribe la prueba. Tu Stockhouse está ahora en el hito 0.5.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Probar migraciones](../testing-migrations/README.es.md)
