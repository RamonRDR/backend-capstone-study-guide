# Registrar quién lo hizo

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Registrar quién cambió las existencias en la misma transacción que el cambio

## Prerrequisitos

[Secretos del servicio](../secrets-of-the-service/README.es.md), con las fugas plantadas deshechas y todas las pruebas pasando.

## Conceptos

El servicio rechaza una corrección de quien vende, pero la segunda mitad del pedido de Marina sigue abierta: "quiero saber quién lo hizo". El historial tiene el cambio y el momento, y ningún nombre.

Cuatro decisiones:

- **La autoría es una columna del movimiento**, `user_id`, escrita por el mismo `INSERT`. Está en la transacción del cambio, así que no hay cambio sin autoría ni autoría de un cambio que no ocurrió. Una línea de log estaría fuera de la transacción y podría no coincidir.
- **La persona viene del token**, nunca del cuerpo. Lo que el cliente escribe sobre sí mismo no es evidencia.
- **Las filas antiguas quedan vacías.** Nadie registró quién las hizo. Un usuario llamado "desconocido" parecería un hecho, y `NULL` dice la verdad.
- **Solo gerentes ven los nombres**, en el campo `by`, porque Marina dijo que quien vende no los necesita.

Una reserva necesita dos nombres, `created_by` y `closed_by`, porque una persona puede apartarla y otra entregarla.

## Ejemplos

Las columnas vinieron con la migración 0004. Trae las pruebas completas de acceso y mira cómo fallan tres con `python -m pytest -q tests/test_access.py`:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/tests/test_access.py tests/test_access.py
```

En `app/stock.py`, `change_balance` recibe a la persona y escribe la autoría. Todo movimiento pasa por aquí, así que un lugar basta:

```python
def change_balance(session: Session, person: Person, sku: str, code: str, change: int, reason: str) -> tuple[int, int]:

    # and at the end of the same function
    movement = session.scalar(insert(Movement).values(
        product_id=product, warehouse_id=warehouse, change=change, reason=reason, user_id=person.id).returning(Movement.id))
```

En `record_movement`, pasa la persona. La clave también pertenece a quien la envió, así que otra persona que la repita no recibe la respuesta guardada:

```python
        movement, balance = change_balance(session, person, sku, warehouse, change, reason)

        return once(session, key, {"by": person.id, "movement": [sku, warehouse, reason, quantity]}, work)
```

En `app/catalog.py`, importa `User` de `app.models` y `MANAGER` de `app.rules`. La función `list_movements` recibe `role: str` después de `engine` y empieza así:

```python
    columns = [Movement.id, Warehouse.code.label("warehouse"), Movement.change, Movement.reason, Movement.created_at]
    if role == MANAGER:
        columns.append(User.username.label("by"))
    with transaction(engine) as session:
        query = (select(*columns).join(Warehouse, Warehouse.id == Movement.warehouse_id)
                 .outerjoin(User, User.id == Movement.user_id)
                 .where(Movement.product_id == product_id(session, sku)))
```

El `outerjoin` conserva los movimientos sin autoría. El resto repite el mismo paso en transferencias, reservas y rutas. Haz un commit, copia los tres archivos y lee lo que muestra `git diff` antes de aceptarlo:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.4/app/stock.py app/stock.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/catalog.py app/catalog.py
cp ../backend-capstone-study-guide/stockhouse/0.4/app/routes.py app/routes.py
git diff app
python -m pytest -q
```

Reinicia el servicio. Ana vende, Marina corrige, y Ana intenta vender demasiado:

```bash
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=2
python call.py marina POST /movements sku=LAMP-E27 warehouse=NORTH reason=correction quantity=-1
python call.py ana POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=500
python call.py marina GET "/products/LAMP-E27/movements?limit=3"
python call.py ana GET "/products/LAMP-E27/movements?limit=1"
```

## Resultados esperados

La suite termina con `151 passed`, contando tu `tests/test_secrets.py`. Las tres últimas respuestas, en Linux con PostgreSQL 17 en Docker:

```text
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"19 units of LAMP-E27 are available in NORTH.","available":19}
200 {"items":[{"id":16,"warehouse":"NORTH","change":-1,"reason":"correction","created_at":"2026-12-28T02:21:26.152454Z","by":"marina"},{"id":15,"warehouse":"NORTH","change":-2,"reason":"sale","created_at":"2026-12-28T02:21:25.872797Z","by":"ana"},{"id":14,"warehouse":"NORTH","change":-1,"reason":"sale","created_at":"2026-12-28T02:21:22.043211Z","by":null}],"next":14}
200 {"items":[{"id":16,"warehouse":"NORTH","change":-1,"reason":"correction","created_at":"2026-12-28T02:21:26.152454Z"}],"next":16}
```

La venta rechazada no dejó línea ni autoría. Marina ve nombres, y `null` en el movimiento de antes de esta lección. Ana ve la misma corrección sin el campo `by`. El campo está ausente: un `null` ahí diría "antes del inicio de sesión", y eso es falso.

## Errores comunes

Hacer obligatorio `user_id` en la migración: PostgreSQL la rechaza, porque las filas antiguas no tienen valor, y la salida fácil es inventar uno. Usar `join` en lugar de `outerjoin`: los movimientos antiguos desaparecen de la lista de quien gestiona. Copiar el nombre de usuario en el movimiento: si el nombre cambia, el historial tiene dos nombres para una persona.

## Seguridad

Este registro dice qué cuenta actuó, no qué mano estaba en el teclado. Una contraseña compartida le quita el valor, así que cada persona necesita la suya. Tampoco cubre a quien escribe SQL directamente en la base de datos. Y volver atrás desde la migración 0004 borra todas las autorías.

## Actividad guiada

1. Ana deja la tienda. Predice qué hace cada comando, ejecútalos y después lee el historial como marina. ¿Qué muestra `by` en la venta de Ana?

```bash
python tools/sql.py "DELETE FROM tokens; DELETE FROM users WHERE username = 'ana'"
python -m app.users disable ana
```

2. Lista las correcciones con su autoría, usando la consulta de abajo. Sabes que marina hizo dos de las que están vacías, en [Permiso en cada operación](../permission-on-each-operation/README.es.md). ¿Puedes rellenar el nombre ahora?

```bash
python tools/sql.py "SELECT m.id, m.change, u.username FROM movements AS m LEFT JOIN users AS u ON u.id = m.user_id WHERE m.reason = 'correction' ORDER BY m.id"
```

3. Alguien propone una tabla `audit`, escrita por una segunda transacción justo después del cambio, "para que `stock.py` quede limpio". Describe dos formas en que la tabla y los movimientos no coinciden.

Compara con la [respuesta](../answers/README.es.md#registrar-quién-lo-hizo) y trae a Ana de vuelta para la próxima lección:

```bash
python tools/sql.py "UPDATE users SET active = true WHERE username = 'ana'"
```

## Resumen

La autoría entra con el cambio, en una transacción, y viene del token. Lo que no se registró queda vacío, y solo quien necesita los nombres los ve.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Secretos del servicio](../secrets-of-the-service/README.es.md) · [Siguiente: Revisión básica de seguridad](../basic-security-review/README.es.md)
