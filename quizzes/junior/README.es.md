# Quiz Junior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escribe tus respuestas antes de abrir la página de respuestas. Compáralas de forma exacta: una letra, verdadero o falso, o el texto.

## Pregunta 1

Marina envía un mensaje nuevo: "El viernes el camión salió sin la lista de cajas, así que necesitamos una impresora en Norte." Tú separas el mensaje antes de planear nada. ¿Qué frase es un hecho?

- **A.** El almacén Norte necesita una impresora.
- **B.** El camión suele salir sin su lista.
- **C.** El camión salió sin su lista el viernes.
- **D.** El servicio debe imprimir una lista para cada camión.

## Pregunta 2

Los datos de ejemplo tienen 3 productos y 2 almacenes. La tabla `balances` tiene tres filas: 25 lámparas en Norte, 0 lámparas en Sur y 65 cables en Norte. ¿Qué número aparece en la columna `stored`?

```sql
SELECT count(*) AS lines, count(b.quantity) AS stored
FROM products AS p
CROSS JOIN warehouses AS w
LEFT JOIN balances AS b ON b.product_id = p.id AND b.warehouse_id = w.id;
```

## Pregunta 3

Una vez al mes, alguien cuenta los estantes de un almacén. Marina quiere guardar cada conteo, con su fecha y su persona, y compararlos después. ¿Qué operación registra un conteo nuevo?

- **A.** `POST /counts`, que responde 201 con el conteo nuevo
- **B.** `PUT /warehouses/NORTH/count`, que responde 200 con el conteo
- **C.** `GET /counts/new`, que responde 200 con el conteo nuevo
- **D.** `POST /updateWarehouseCount`, que responde 200 con "ok"

## Pregunta 4

Estas dos sentencias se ejecutan en PostgreSQL. Verdadero o falso: la segunda es rechazada, porque `NULL` no es un número mayor o igual que cero.

```sql
CREATE TEMP TABLE shelf (units integer CHECK (units >= 0));
INSERT INTO shelf VALUES (NULL);
```

- Verdadero
- Falso

## Pregunta 5

Para ganar tiempo, una persona del equipo lanza `HTTPException(404)` de FastAPI dentro de una función de `app/catalog.py`. Las rutas responden como antes. Mañana, un comando de la terminal llamará a la misma función. ¿Cuál es el problema?

- **A.** El comando no puede importar el archivo, porque FastAPI solo funciona dentro de un servidor.
- **B.** La transacción no se deshace, porque la excepción pertenece a otra biblioteca.
- **C.** La respuesta se vuelve más lenta, porque la excepción cruza una capa más del servicio.
- **D.** El comando recibe una respuesta de HTTP, cuando solo necesita saber qué falta.

## Pregunta 6

La tabla `products` tiene 3 filas. En `app/database.py`, `transaction` abre una transacción, confirma al final y deshace todo cuando una excepción la cruza. ¿Cuántas filas tiene la tabla después de este código?

```python
for sku in ("PLUG-3", "FUSE-5"):
    try:
        with transaction(engine) as session:
            session.execute(insert(Product).values(sku=sku, name="New"))
            if sku == "FUSE-5":
                raise Refusal("Not this one.")
    except Refusal:
        pass
```

## Pregunta 7

Cada almacén tiene su horario, que puede cambiar de un día de la semana a otro. Un almacén abre una vez al día. La tabla tiene `warehouse_id`, `weekday`, `opens_at` y `closes_at`. ¿Qué clave primaria hace que la base de datos rechace dos horarios distintos para el mismo día?

- **A.** Solo `warehouse_id`
- **B.** El par `warehouse_id` y `weekday`
- **C.** Una columna nueva `id`, creada por la base de datos
- **D.** Las tres columnas `warehouse_id`, `weekday` y `opens_at`

## Pregunta 8

Se están rechazando muchos inicios de sesión, y el equipo quiere una línea en el log para cada uno. ¿Qué campos puede tener la línea sin el riesgo de guardar un secreto?

- **A.** La hora, la ruta y el texto enviado en `username`
- **B.** La hora, la ruta, el estado y el número de la petición
- **C.** La hora, la ruta y las 4 primeras letras de la contraseña
- **D.** La hora, la ruta y el cuerpo completo, en el nivel `debug`

## Pregunta 9

Un camión lleva de 1 a 40 cajas. Dos errores son fáciles de cometer en el código: escribir `< 40` en lugar de `<= 40`, o teclear 41 como límite. ¿Qué par de cantidades en una prueba detecta los dos errores?

- **A.** 1, aceptado, y 100, rechazado
- **B.** 39, aceptado, y 40, aceptado
- **C.** 41, rechazado, y 42, rechazado
- **D.** 40, aceptado, y 41, rechazado

## Pregunta 10

La persona que vende y tiene el `id` 2 dice: "Intenté entregar una reserva y la pantalla dijo que el servicio falló." Estas son las líneas del log, acortadas. ¿Qué número de petición lleva al fallo de esta persona?

```json
{"level": "info", "event": "request", "request": "c41a90be77d3520f", "route": "/reservations/{id}/deliver", "status": 409, "user": 2}
{"level": "error", "event": "defect", "request": "08d6f21b9ae4c375", "error": "KeyError"}
{"level": "error", "event": "request", "request": "08d6f21b9ae4c375", "route": "/reservations/{id}/deliver", "status": 500, "user": 3}
{"level": "error", "event": "defect", "request": "5e0b7c93d1f2486a", "error": "KeyError"}
{"level": "error", "event": "request", "request": "5e0b7c93d1f2486a", "route": "/reservations/{id}/deliver", "status": 500, "user": 2}
{"level": "info", "event": "request", "request": "b7f35c08e2196ad4", "route": "/movements", "status": 201, "user": 2}
```

## Pregunta 11

La imagen de Stockhouse arranca y responde. Alguien ejecuta las pruebas dentro de ella con `docker compose run --rm api python -m pytest` y lee `No module named pytest`. ¿Qué significa esto?

- **A.** La imagen está bien: tiene solo lo que el servicio necesita para funcionar.
- **B.** La imagen está vieja: hay que construirla de nuevo con `--no-cache`.
- **C.** El usuario está mal: sin root, Python no ve los paquetes.
- **D.** La lista está mal: falta `pytest` en `runtime.txt`.

## Pregunta 12

Marina quiere ver lo que está apartado. Tú escribes el requisito de la próxima versión. ¿Qué frase puede comprobar con sí o no una persona que no te conoce?

- **A.** "La lista de reservas abiertas es simple y muestra lo que importa a quien vende."
- **B.** "La lista de reservas abiertas usa un índice, así que abre lo más rápido posible."
- **C.** "Quien vende ve las reservas abiertas de un producto, con la referencia de cada una."
- **D.** "Quien vende gestiona las reservas de un producto de forma completa y práctica."

---

[Guía](../../docs/localized/README.es.md) · [Respuestas](../../quizzes/junior/answers/README.es.md)
