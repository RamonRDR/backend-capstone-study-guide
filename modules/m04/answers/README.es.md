# M04: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## La primera porción completa

1. La prueba del código repetido necesita solo un caso más en su lista. La otra es nueva:

```python
def test_a_new_warehouse(shop):
    body = {"code": "EAST", "name": "East"}
    response = shop.post("/warehouses", json=body)
    assert (response.status_code, response.json()) == (201, body)


@pytest.mark.parametrize(("path", "body"), [
    ("/products", {"sku": "LAMP-E27", "name": "Again"}), ("/warehouses", {"code": "NORTH", "name": "Again"})])
```

En `app/catalog.py`, importa también `Warehouse`:

```python
def add_warehouse(engine: Engine, code: str, name: str) -> dict:
    with transaction(engine) as session:
        new = insert(Warehouse).values(code=code, name=name).on_conflict_do_nothing(index_elements=["code"])
        if session.scalar(new.returning(Warehouse.id)) is None:
            raise AlreadyExists(f"There is already a warehouse {code}.")
    return {"code": code, "name": name}
```

Y en `app/routes.py`:

```python
@router.post("/warehouses", status_code=201, response_model=schemas.Warehouse)
def add_warehouse(body: schemas.Warehouse, database: Database) -> dict:
    return catalog.add_warehouse(database, **body.model_dump())
```

```text
39 passed in 3.84s
```

Las dos funciones son casi iguales. Déjalas así. Una función para las dos necesitaría la tabla y la columna como parámetros y sería más difícil de leer que doce líneas repetidas.

2. No. Todas las pruebas pasan con la versión de esa persona, porque cada prueba envía una petición a la vez. Con una pausa entre los dos pasos y dos peticiones iguales juntas, aquí una recibió 201 y la otra terminó en un `IntegrityError`, que un cliente ve como 500. Las dos búsquedas no encontraron nada, y la restricción detuvo el segundo `INSERT`. Los datos siguen bien, pero la respuesta es una caída en lugar de un 409 útil. Con `ON CONFLICT`, las mismas dos peticiones recibieron 201 y 409.

3. Por ejemplo: "`POST /products` y `POST /warehouses`: 201, 409, 422, desde 0.3. Entraron después del primer plan, porque R1 las pedía y ninguna historia empezaba con un producto nuevo." Una buena entrada tiene el éxito, los dos rechazos y el motivo, para que nadie crea que el plan siempre las tuvo.

[Volver a la lección](../first-complete-slice/README.es.md)

## Reglas de negocio en un solo lugar

1 y 2. Las funciones del hito:

```python
def check_transfer(origin: str, destination: str, quantity: int) -> None:
    check_units(quantity)
    if origin == destination:
        raise InvalidRequest("destination", "The destination must be another warehouse.")


def check_open(state: str) -> None:
    """A reservation leaves the state "open" once, and never comes back."""
    if state != OPEN:
        raise ReservationClosed(f"The reservation was already {state}.", state=state)
```

Una prueba posible para la transferencia. "Mover 26" necesita el saldo, y "un almacén que no existe" necesita la tabla, así que no están aquí:

```python
@pytest.mark.parametrize(("destination", "quantity", "field"), [("NORTH", 10, "destination"), ("SOUTH", 0, "quantity")])
def test_a_transfer_that_never_makes_sense(destination, quantity, field):
    rules.check_transfer("NORTH", "SOUTH", 1)
    with pytest.raises(rules.InvalidRequest) as refusal:
        rules.check_transfer("NORTH", destination, quantity)
    assert refusal.value.extra["errors"][0]["field"] == field
```

Su segunda línea envía una transferencia correcta. Sin ella, una función que lo rechaza todo podría pasar.

3. Con `>=`, fallan los dos casos que sacan exactamente lo disponible: 25 de 25, y 5 de 25 con 20 apartadas. Con `available = balance`, solo falla un caso: 10 de 25 con 20 apartadas. Marina vería el primer defecto como "no puedo vender la última lámpara", y el segundo como un cliente cuyas lámparas reservadas desaparecieron.

4. La longitud es forma: `schemas.py`, y la columna de la tabla repite el límite. La reserva abierta es una regla, que recibe el estado como valor. La existencia de un almacén es una búsqueda: la hace `catalog.py`, que solo toma prestado el rechazo `NotFound` de `rules.py`.

[Volver a la lección](../business-rules-in-one-place/README.es.md)

## Registrar movimientos

1. Cuatro de los seis ejemplos tienen prueba:

| Ejemplo | Prueba |
|---|---|
| Retirar 10 | `test_a_sale_leaves_one_line_in_the_history` |
| Retirar 25 | `test_the_last_unit_can_be_sold` |
| Retirar 26 | `test_a_refused_sale_changes_nothing` |
| 10, con 20 apartadas | Ninguna: todavía no se puede apartar nada |
| 0 o -5 | `test_a_quantity_that_makes_no_sense` |
| 20 vendedores y 5 lámparas | Ninguna: nada hace esperar al segundo vendedor |

La última línea es un defecto conocido de la versión de hoy. Anótalo: es el motivo de la lección [Peticiones simultáneas](../simultaneous-requests/README.es.md).

2. Las respuestas son 201 con saldo 8, 201 con saldo 7, 422, 404 y 409 con 0 disponibles. Los saldos:

```text
product_id  warehouse_id  quantity
1           1             15
1           2             0
2           1             65
3           2             7
(4 rows)
```

La última venta ya había insertado un saldo de 0 para el interruptor en el Norte, dentro de su transacción. El rechazo también lo deshizo, así que no hay ninguna línea para él.

3. El cliente recibe `500 Internal Server Error`. El Norte sigue con 15 lámparas, `disagreements.sql` no devuelve ninguna línea, y el historial no creció. La actualización del saldo ocurrió, y la transacción la descartó. La respuesta es texto simple y no el formato de M02, porque nadie planeó ese error. M05 añade un tratamiento para esos casos.

4. El servicio calcula el nuevo saldo y responde 0, que es lo que lee la prueba. La tabla todavía dice 25. La fixture encuentra la diferencia entre la tabla y su historial:

```text
ERROR tests/test_stock.py::test_the_last_unit_can_be_sold - assert [(1, 1, 25...
2 failed, 9 passed, 3 errors in 1.91s
```

Una respuesta correcta sobre datos incorrectos es una forma común de esconder un defecto. Después de un cambio, mira el estado y no solo la respuesta.

[Volver a la lección](../recording-movements/README.es.md)

## Transferencias y transacciones

1. Los dos lados de una transferencia siempre suman cero, así que la consulta suma lo que debería anularse:

```sql
-- Do the two sides of every transfer add up to zero? A correct database returns no line.
SELECT product_id, sum(change) AS missing
FROM movements
WHERE reason = 'transfer'
GROUP BY product_id
HAVING sum(change) <> 0;
```

```text
product_id  missing
1           -10
(1 rows)
```

Después de la reparación y de una transferencia al Sur, devuelve `(0 rows)`. La consulta tiene un límite: una mitad que pierde 10 y otra que gana 10 se anularían. Es una buena alarma y no una demostración. Lo que evita el problema es la transacción.

2. Lo rechaza el esquema, con 422 y el mensaje `Input should be 'purchase', 'sale' or 'correction'`. La tabla debe aceptar `transfer`, porque el servicio lo escribe. Solo el borde de la API sabe que vino de un cliente.

3. Por ejemplo, en el dominio: "motivo: `purchase`, `sale`, `correction` o `transfer`. Un cliente nunca envía `transfer`". Y la elección pequeña: "Una transferencia tiene un motivo propio. Otra opción: una venta y una compra. Motivo: el informe de lo vendido contaría cajas que nunca salieron de la tienda." Tu texto es bueno si nombra la opción, dice qué número quedaría mal y no deja ninguna pregunta abierta.

[Volver a la lección](../transfers-and-transactions/README.es.md)

## Reservas

1. Solo se acepta la primera línea de la tabla:

| Estado ahora | Liberar | Entregar |
|---|---|---|
| `open` | 200, `released` | 200, `delivered` |
| `released` | 409, estado `released` | 409, estado `released` |
| `delivered` | 409, estado `delivered` | 409, estado `delivered` |

Por ejemplo, liberar una reserva que ya se entregó:

```text
409 {"type":"/problems/reservation-closed","title":"The reservation is closed","status":409,"detail":"The reservation was already delivered.","state":"delivered"}
```

2. Responde 409, unidades insuficientes. La reserva todavía está abierta cuando la venta pregunta, así que sus 20 unidades están apartadas contra ella misma, y solo 5 están disponibles. Fallan tres pruebas:

```text
3 failed, 22 passed in 5.00s
```

Con una reserva de 5, el orden equivocado pasaría. El orden dentro de una transacción importa para las reglas, aunque nadie de fuera vea el medio.

3. Responde 409, con 5 disponibles. La elección es a propósito. Si la corrección pasara, 20 unidades estarían prometidas y existirían 19, y el servicio habría decidido en silencio que algún cliente se queda sin las suyas. Una persona debe decidir quién espera: liberar una reserva, corregir y apartar otra vez lo que todavía quepa. El precio es que el sistema conserva un saldo equivocado hasta que alguien lo haga.

La elección pequeña: "Una corrección también respeta las unidades apartadas. Otra opción: aceptarla y dejar que la cantidad disponible baje de cero. Motivo: alguien debe decidir qué cliente espera." La elección contraria también es defendible, si tu texto dice quién se entera, y cómo, de que una promesa no se puede cumplir.

4. El rechazo ahora lleva `state`, así que muchas veces el cliente no necesita una segunda petición. Y existe `GET /reservations/{id}`. El consejo antiguo no tenía dirección, porque el plan de M02 no tenía una operación que lee una reserva. Una buena corrección añade la operación con 200, 404 y 422 y cambia el consejo a "mira `state`: ya se liberó o se entregó".

[Volver a la lección](../reservations/README.es.md)

## Peticiones simultáneas

1. Las dos ejecuciones venden 5 unidades y dejan 0. Sin opciones:

```text
units before:          5
sellers at once:       20
sales accepted:        5
sold without stock:    0
balance in the table:  0
```

La ejecución con 5 vendedores era la más peligrosa en M01, porque aceptaba el número correcto de ventas y dejaba 4 en la tabla. Ahora deja 0. El precio es tiempo: 20 vendedores tardaron 1,4 s aquí, contra 0,5 s de la versión equivocada.

Sin la transacción, se aceptan otra vez 20 ventas. Con autocommit, cada sentencia es su propia transacción, así que el bloqueo termina junto con el `SELECT`, antes de que el vendedor decida. Un bloqueo vale tanto como la transacción que lo sostiene.

2. Una transferencia bloquea el Norte y quiere el Sur, mientras la otra bloquea el Sur y quiere el Norte. Cada una espera a la otra para siempre: un deadlock. PostgreSQL lo nota después de cerca de un segundo, que es su valor por defecto, y detiene una de las dos. El log del servidor dice `deadlock detected`, y `transaction` convierte el error en 503, "nada cambió, inténtalo más tarde". Las cuatro ejecuciones aquí tardaron de 6 a 8 segundos.

Las existencias siguieron bien, pero se rechazaron peticiones honestas. La palabra es `sorted`: ahora cada transferencia bloquea sus filas en el orden de los códigos, así que nadie retiene la segunda fila mientras espera la primera:

```python
        # Always in the order of the codes: two transfers in opposite directions never wait for each other.
        balances = {code: change_balance(session, sku, code, changes[code], rules.TRANSFER)[1] for code in sorted(changes)}
```

```text
1 passed, 26 deselected in 0.69s
```

3. Un ejemplo, abreviado: "El experimento de la primera semana vendió 20 unidades cuando había 5. Podíamos confiar en el `CHECK` de la tabla, usar un solo `UPDATE` con la condición adentro, usar `SERIALIZABLE` o bloquear la fila antes de leerla. Elegimos el bloqueo: la regla queda en Python, donde se prueba sola. Las peticiones del mismo producto en el mismo almacén se esperan entre sí, así que la transacción debe ser corta. Si un producto se vuelve tan solicitado que la espera molesta, mirar otra vez el `UPDATE` único." La página completa está en `stockhouse/0.3/docs/decisions`.

Una buena página también dice lo que nadie va a notar: una función nueva que olvida el bloqueo. Solo una prueba con peticiones simultáneas lo encuentra, y M06 hace que esa prueba no dependa de la suerte.

[Volver a la lección](../simultaneous-requests/README.es.md)

## Reintentos seguros

1. El cliente no sabe nada, y la venta ocurrió: el Norte tiene 60 cables. La repetición no cambia nada y trae la respuesta perdida. El `id` puede ser otro en tu caso:

```text
no answer: did it work or not?
200 {"sku":"CABLE-10","balances":[{"warehouse":"NORTH","quantity":60,"available":60},{"warehouse":"SOUTH","quantity":0,"available":0}]}
201 {"id":9,"sku":"CABLE-10","warehouse":"NORTH","change":-5,"reason":"sale","balance":60}
```

El `balance` guardado es el de aquel momento. Si hubo otras ventas en medio, está viejo, y aun así responde a la pregunta "¿funcionó mi venta?".

2. Otro cliente: una clave nueva, porque es otra venta. Después de 503: la misma clave, porque quizá el cliente no sabe qué pasó. Después de 409: la misma clave funciona, porque el rechazo no la usó, y la petición se decide otra vez con las existencias de ahora. Después de 422: el cuerpo cambió, así que es otra petición. La clave antigua no se usó y funcionaría, pero la regla simple es una clave para cada cuerpo.

3. La clave existe, la venta no, y no hay respuesta guardada. Cada repetición encuentra la clave y cree que el trabajo se hizo, así que la venta se pierde y nadie lo sabe. En el orden contrario, la venta existe sin su clave, y la repetición vende dos veces. Una sola transacción es el único orden sin un momento malo.

4. Este es el final de `transfer`, después de `changes`. `reserve` cambia del mismo modo, y las dos rutas reciben `key: Key = None`:

```python
    def work() -> dict:
        # Always in the order of the codes: two transfers in opposite directions never wait for each other.
        balances = {code: change_balance(session, sku, code, changes[code], rules.TRANSFER)[1] for code in sorted(changes)}
        return {"sku": sku, "quantity": quantity, "origin": origin, "destination": destination,
                "origin_balance": balances[origin], "destination_balance": balances[destination]}

    with transaction(engine) as session:
        return once(session, key, {"transfer": [sku, origin, destination, quantity]}, work)
```

Compara con el hito, o copia sus dos archivos si te perdiste. Solo deben cambiar espacios y comentarios:

```bash
git diff --no-index ../backend-capstone-study-guide/stockhouse/0.3/app/stock.py app/stock.py
git diff --no-index ../backend-capstone-study-guide/stockhouse/0.3/app/routes.py app/routes.py
```

A liberar y entregar los protege el estado: la segunda petición no encuentra la reserva abierta y recibe 409 con el `state`. Así el cliente sabe que ya se hizo. La página de la decisión es buena si dice por qué el servicio no adivina, por qué el encabezado es opcional, por qué la clave y el cambio van en una transacción y quién limpia la tabla. En el hito, las claves antiguas se borran a mano.

[Volver a la lección](../safe-retries/README.es.md)

## Listas e informes

1. Tres peticiones con 2, que traen 2, 2 y 1. Una petición con 5, y una con 6. Con 5, la sexta fila no existe, así que `next` es `null` y el cliente se detiene. Sin la fila extra, un servicio que ve una página llena solo puede adivinar: si responde "quizá hay más", el cliente con 5 hace una segunda petición, vacía. Con 2 y con 6, la última página no está llena, así que nada cambia.

2. La función `page` nunca ve una fila extra, así que `next` es siempre `null`. El cliente cree que la primera página es todo y pierde el resto sin ningún error:

```text
FAILED tests/test_catalog.py::test_pages_give_each_item_once[1] - AssertionEr...
FAILED tests/test_catalog.py::test_pages_give_each_item_once[2] - AssertionEr...
FAILED tests/test_catalog.py::test_pages_give_each_item_once[3] - assert [-20...
FAILED tests/test_catalog.py::test_a_sale_between_two_pages_repeats_nothing
4 failed, 14 passed in 3.23s
```

Con los límites 5 y 6 la prueba pasa, porque la lista entera cabe en una página. Una prueba de páginas necesita un límite menor que la lista.

3. Un ejemplo: "Los interruptores se acabaron, y solo 5 cables están libres, porque 60 están prometidos a un pedido, así que mira primero esos dos. La lista no sabe a qué velocidad se vende cada producto ni cuántos quieres conservar, así que dinos un mínimo si quieres un aviso." Un buen mensaje usa `available` y no solo `quantity`, dice qué hacer y no promete lo que el servicio no puede saber.

4. El final de cada comando, ejecutado en Linux con PostgreSQL 17 en Docker:

```text
111 passed in 14.22s
Milestone 0.3, database running: 0 problem(s).
```

El número de pruebas depende de las que escribiste. El último comando nombra solo archivos que cambiaste a propósito, como `settings.py`, con los espacios alrededor de la dirección, de M00, y quizá carpetas `__pycache__`. El verificador vendió 10 unidades con 30 peticiones simultáneas, así que Q1 ahora también está demostrado desde fuera. Para quitar sus datos, usa `start-again.sql` y el seed.

Tus documentos son buenos si cada ejemplo de la página de aceptación tiene una prueba, si el contrato nombra las trece operaciones y si la lista de preguntas abiertas está vacía.

[Volver a la lección](../lists-and-reports/README.es.md)
