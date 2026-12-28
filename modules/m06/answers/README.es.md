# M06: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Un plan de pruebas por riesgo

1. Un orden posible, con el estado de 0.4:

| Riesgo | Nivel | Hoy |
|---|---|---|
| Dos ventas pasan por las mismas unidades | Peticiones simultáneas | `test_stock.py`, con algo de suerte |
| Una regla acepta lo que debería rechazar | La regla sola | `test_rules.py` |
| Una migración pierde o cambia filas antiguas | Migraciones con datos | Nadie: `test_database.py` solo migra tablas vacías |
| Una operación abierta, o un rol que hace demasiado | A través de la API, para cada operación | `test_access.py` |
| Un programa que usa la API deja de funcionar | El contrato solo, comparado con el anterior | Nadie |
| Una lista repite o pierde líneas | A través de la API | `test_catalog.py` |

El contrato es un nivel que la primera tabla no tenía. No necesita base de datos ni petición, porque FastAPI lo escribe a partir del código. Los dos "nadie" se convierten en lecciones de este módulo.

2. El hito deja fuera la velocidad con muchas personas, porque nadie pidió un número; PostgreSQL, FastAPI y scrypt, que tienen sus propias pruebas; y la red entre la tienda y el servicio.

Un buen plan tiene un orden que puedes defender con una pérdida, un nivel con motivo, al menos un "nadie" honesto y una parte que queda fuera a propósito. La página completa está en `stockhouse/0.5/docs/testing.md`.

[Volver a la lección](../a-test-plan-by-risk/README.es.md)

## Probar las reglas

1. Cuando todo está apartado, todo se puede vender otra vez. En Python, `0 or balance` da `balance`, así que una cantidad disponible de cero se convierte en la estantería completa. La tabla solo tenía cero disponible con la estantería vacía, donde el resultado es el mismo, y en una compra, que nunca se rechaza.

2. El Norte tiene 25 lámparas, todas apartadas, y alguien quiere una: `(25, 25, -1, 0)`. El bucle se detuvo en un saldo de 1, lo que es correcto y dice poco. Este ejemplo puede ir a `docs/acceptance.md`.

```text
FAILED tests/test_rules.py::test_the_refusal_says_how_many_are_available[25-25--1-0]
1 failed, 19 passed in 0.04s
```

Los archivos del hito no tienen este caso, así que desde aquí tu suite tiene una prueba más que ellos.

3. El primer cambio falla en tres lugares: en el bucle, en 10 de 25 con 20 apartadas y en tu caso nuevo. En los demás no hay nada apartado, y los dos números son iguales. El segundo no falla en ningún lugar, ni en 35 216 casos, y no falta una prueba: las unidades que llegan nunca superan lo disponible, porque ese número nunca baja de cero. Las dos versiones hacen lo mismo. La condición está ahí para quien lee, y para dejar entrar una compra si algún día un defecto dejara lo disponible por debajo de cero.

4. Las dos respuestas son buenas. El hito conserva solo la tabla, porque la regla es corta y el caso que encontró el bucle ahora es un ejemplo. Si la regla crece, con un inventario mínimo por ejemplo, el bucle merece su lugar. Esta guía borra `test_lab.py` aquí.

[Volver a la lección](../testing-the-rules/README.es.md)

## Probar con PostgreSQL

1. Dos pruebas fallan, las dos sobre el encabezado `Idempotency-Key`. La clave `till-1-0042` quedó de una prueba anterior, así que el servicio da la respuesta guardada o rechaza la petición. Sola, la misma prueba pasa. Una prueba cuyo resultado depende de sus vecinas es la señal de un estado que se filtra.

```text
FAILED tests/test_stock.py::test_a_repeated_request_changes_the_stock_once - ...
FAILED tests/test_stock.py::test_a_key_belongs_to_one_request - AssertionErro...
```

2. Toda prueba que usa la base de datos se detiene con un error, porque `movements` apunta a `products`. PostgreSQL solo vacía una tabla a la que otras apuntan cuando están en el mismo comando:

```text
DETAIL:  Table "movements" references "products".
HINT:  Truncate table "movements" at the same time, or use TRUNCATE ... CASCADE.
```

Así que una tabla olvidada con clave foránea hace ruido, y una sin ella, como `request_keys`, queda en silencio. No sigas la sugerencia de `CASCADE`: escondería que la lista está incompleta.

3. Todo pasa, y es una buena noticia: ninguna prueba depende del número de una fila. La opción se queda porque así los números de un fallo son iguales en cada ejecución y más fáciles de comparar.

4. En un intento aquí, una ejecución pasó y la otra terminó con `44 passed, 105 errors`, porque la segunda borró el esquema de la primera. Tus números serán otros. Con un esquema para cada ejecución, las dos pasaron. La última lección de este módulo usa esto.

5. Una buena página tiene los tiempos medidos, la opción que deshace una transacción con el motivo del rechazo y una consecuencia incómoda. La del hito dice que una tabla nueva debe estar en los modelos, o nadie la limpia.

[Volver a la lección](../testing-with-postgresql/README.es.md)

## Probar el contrato

1. Cuatro cambios que rompen, y las dos pruebas fallan. Una línea del código alcanzó tres operaciones:

```text
POST /movements: the maximum of quantity is now 100000.0
POST /movements: the minimum of quantity is now -100000.0
POST /reservations: the maximum of quantity is now 100000.0
POST /transfers: the maximum of quantity is now 100000.0
4 breaking change(s).
```

2. `0 breaking change(s).`, y solo falla `test_the_promise_is_up_to_date`. El cambio es compatible.
3. El mismo resultado, pero merece una duda. Un cliente que tiene un color para cada uno de los tres estados recibe uno que no conoce. Si el contrato pide a los clientes que acepten estados desconocidos, es compatible. Si no, rompe a alguien.
4. También `0 breaking change(s).`, y este es el peor de los cuatro. El campo y el tipo son los mismos, y un token de 60 minutos parece uno de 60 segundos. La herramienta compara formas, y este es un cambio de significado.

Acepta el 2 con un `save`. En el 1, primero pregunta quién envía más de 100 000 unidades y, si la respuesta es "nadie", anúncialo en el changelog. En el 3, escribe la regla en el contrato antes de que aparezca el estado. Rechaza el 4: un campo nuevo, `expires_in_minutes`, dice lo mismo sin cambiar el anterior.

Por eso existe la segunda prueba. Falla en los cuatro, así que en los cuatro una persona debe mirar la diferencia de `contract.json` antes de decir que sí.

[Volver a la lección](../testing-the-contract/README.es.md)

## Probar peticiones simultáneas

1. La reserva es diferente:

```text
E       assert (201, None) == (409, 5)
E       assert (201, None) == (409, 5)
E       AssertionError: nobody waited for the lock
```

Una venta y una transferencia leen el 25 anterior, deciden que 10 pueden salir y entonces se detienen en su propio `UPDATE`, porque el primer vendedor retiene la fila. Alguien queda bloqueado, pero demasiado tarde: la decisión ya estaba tomada, y la respuesta es 201. Una reserva no cambia el saldo, así que sin el bloqueo nunca espera a nadie.

2. Pasa en los dos casos, cinco veces de cinco aquí. El primer vendedor terminó antes de que el segundo leyera algo, así que los dos nunca se encontraron. La prueba parece igual, tiene el mismo nombre y no demuestra nada. Este es el verde más peligroso.

3. Los tres casos fallan con `nobody waited for the lock`, aunque alguien está esperando. Dentro de una transacción, PostgreSQL reúne la información de las sesiones en la primera pregunta y la repite hasta el final. La prueba preguntó demasiado pronto, recibió cero y leyó el mismo cero durante 5 segundos. El manual lo describe en [cómo ver las estadísticas](https://www.postgresql.org/docs/17/monitoring-stats.html). `pg_locks` se lee de nuevo cada vez. Ese error ocurrió de verdad al escribir el hito 0.5. Escribe un comentario sobre él encima de tu consulta, como hace el hito.

[Volver a la lección](../testing-simultaneous-requests/README.es.md)

## Probar migraciones

1. Una prueba falla, la que empieza en 0002:

```text
E             Right contains one more item: (3, -3, 'correction')
FAILED tests/test_migrations.py::test_the_data_of_an_older_version_survives[0002]
```

En el caso de 0003, las filas entraron después de que esa migración ya se había ejecutado, así que su `DELETE` nunca las vio. Cada paso que toca datos necesita una prueba que empiece **antes** de él. La suite de 0.4 no tiene una prueba así: con la misma línea plantada, sus 150 pruebas pasaron aquí.

2. Una prueba falla, con `DID NOT RAISE IntegrityError`: `test_going_back_stops_when_it_would_lose_a_transfer`. La defensa sería "el downgrade debe funcionar siempre". Pero entonces quita líneas del historial, y los saldos no cambian con ellas, así que los dos no coinciden. Un camino de vuelta que se detiene le da a una persona el tiempo de decidir. Cuándo una versión realmente no puede volver es tema de M07.

3. Cuatro de las seis fallan. Las dos que empiezan en una versión antigua se detienen con el mensaje que daría la base de datos de Marina:

```text
column "unit" of relation "products" contains null values
```

La prueba que conserva el historial a la vuelta falla porque sus filas antiguas no tienen `unit`. La comparación con los modelos falla por otro motivo: nadie añadió la columna a `app/models.py`. Esa se callaría en cuanto lo hicieras, y las otras tres seguirían teniendo razón. La forma de añadir una columna así por pasos está en [Cambiar una tabla en uso](../../m03/changing-a-table-in-use/README.es.md).

[Volver a la lección](../testing-migrations/README.es.md)

## Evaluar la suite

1. La prueba aparta 20 de las 25 lámparas. Sin el bloqueo, una segunda entrega también encuentra el estado "open" e intenta sacar 20 más. Solo quedan 5, así que la regla del **inventario** la rechaza con 409, el mismo estado HTTP que la prueba espera de una reserva cerrada. La respuesta correcta llegó por el motivo equivocado. Con 5 lámparas, la estantería tiene suficiente para más entregas, y solo el estado puede impedirlas:

```python
def test_a_reservation_is_delivered_once_by_twenty_requests(shop):
    number = set_aside(shop, 5).json()["id"]
    codes = together(20, lambda _: shop.post(f"/reservations/{number}/deliver").status_code)
    assert (codes.count(200), codes.count(409)) == (1, 19) and units(shop)[0] == (20, 20)
```

Esta prueba todavía depende de la suerte: las peticiones tienen que encontrarse. Cuando plantamos el defecto veinte veces, se escapó cuatro. El archivo que copias en el punto 3 quita la suerte: la prueba hace la primera de las veinte entregas, retiene la fila y solo la libera cuando otra espera.

2. La prueba del hito. Después de cada acción, la cantidad disponible debe ser igual al saldo:

```python
def test_closed_reservations_do_not_reduce_what_is_available(shop):
    for action in ("release", "deliver"):
        number = shop.post("/reservations", json={
            "sku": "CABLE-10", "warehouse": "NORTH", "quantity": 5, "reference": "ORDER-7"}).json()["id"]
        shop.post(f"/reservations/{number}/{action}")
    first = shop.get("/products").json()["items"][0]
    assert (first["quantity"], first["available"]) == (60, 60)
```

Los cables empiezan con 65: los primeros 5 vuelven, y los 5 siguientes salen.

3. `test_the_promise_is_up_to_date` falla, porque la versión es parte del contrato. `python tools/contract.py` no muestra ningún cambio que rompa, así que `python tools/contract.py save` es correcto. Después, aquí:

```text
176 passed in 16.79s
12 of 12 defects caught.
Milestone 0.5, database running: 0 problem(s).
```

La comparación nombra `test_rules.py`, con tu caso de las 25 lámparas todas apartadas, cualquier otra prueba que escribiste y conservaste, y quizá carpetas `__pycache__`.

4. Las unidades apartadas en el Norte bloquearían ventas en el Sur. Marina vería cajas en la estantería del Sur y un servicio que dice que no hay ninguna disponible. La línea nueva de la lista, después de una coma:

```json
{"name": "units set aside in North block South", "file": "app/stock.py", "old": "product_id=product, warehouse_id=warehouse, state=rules.OPEN", "new": "product_id=product, state=rules.OPEN"}
```

```text
MISSED  units set aside in North block South
0 of 1 defects caught.
```

El juez muestra que se escapa, incluso con la suite terminada: todas las pruebas de reservas usan solo el Norte. Una prueba posible, en `tests/test_stock.py`:

```python
def test_units_set_aside_in_north_do_not_block_south(shop):
    assert move(shop, 10).status_code == 201  # 15 in North and 10 in South
    assert set_aside(shop, 15).status_code == 201  # everything in North
    body = {"sku": "LAMP-E27", "warehouse": "SOUTH", "reason": "sale", "quantity": 10}
    assert shop.post("/movements", json=body).status_code == 201
    assert units(shop) == [(15, 0), (0, 0)]
```

Ahora `python tools/judge.py "block South"` dice `caught`. Los archivos del hito se quedan en doce, y tu suite ve más que la nuestra. Déjala así.

[Volver a la lección](../judging-the-suite/README.es.md)
