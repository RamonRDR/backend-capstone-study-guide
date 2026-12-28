# Transacciones y concurrencia

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Lo que mantiene el stock correcto cuando varias peticiones llegan juntas.

## session.begin()

Abre una transacción: todo lo que está dentro ocurre, o no ocurre nada. Una excepción lo deshace.

**Sintaxis**

```python
with Session(engine) as session, session.begin():
    ...
```

**Ejemplo**

```python
# app/database.py gives this block a name, and app/stock.py uses it
with transaction(engine) as session:
    return once(session, key, request, work)
```

**Cuidado:** Dos bloques son dos transacciones. Si cada lado de una transferencia tiene la suya, un rechazo puede dejar las unidades fuera de los dos almacenes.

**Aprende:** [Transferencias y transacciones](../../modules/m04/transfers-and-transactions/README.es.md) · [Documentación](https://docs.sqlalchemy.org/en/21/orm/session_basics.html#framing-out-a-begin-commit-rollback-block)

## Lost update

Nombra el defecto de leer, decidir en el código y después escribir sin bloqueo. Dos peticiones deciden con el mismo número antiguo.

**Sintaxis**

```text
A reads 5        B reads 5
A writes 4       B writes 4
Two units left the shelf, and the balance lost only one
```

**Ejemplo**

```text
python ../backend-capstone-study-guide/practice/m01/risks-and-unknowns/oversell.py
(20 sellers and 5 units, shortened)
sales accepted:        20
sold without stock:    15
```

**Cuidado:** `CHECK (quantity >= 0)` no lo impide, porque cada valor escrito es válido. Bloquea la fila antes de leerla.

**Aprende:** [Riesgos e incertidumbres](../../modules/m01/risks-and-unknowns/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/transaction-iso.html#XACT-READ-COMMITTED)

## FOR UPDATE

Lee una fila y la mantiene bloqueada hasta el final de la transacción. Quien llega después espera y luego ve el nuevo valor.

**Sintaxis**

```sql
SELECT column FROM table_name WHERE key = VALUE FOR UPDATE
```

**Ejemplo**

```python
# app/stock.py, the last lines of locked_balance
session.execute(insert(Balance).values(**here, quantity=0).on_conflict_do_nothing())
return session.scalars(select(Balance.quantity).filter_by(**here).with_for_update()).one()
```

**Cuidado:** Una fila que no existe no se puede bloquear. Por eso la función primero crea un saldo 0.

**Aprende:** [Peticiones simultáneas](../../modules/m04/simultaneous-requests/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-ROWS)

## ON CONFLICT DO NOTHING

Inserta una fila solo si todavía no existe. La base de datos decide, también cuando dos peticiones llegan juntas o cuando los datos iniciales se cargan dos veces.

**Sintaxis**

```sql
INSERT INTO table_name (...) VALUES (...) ON CONFLICT (column) DO NOTHING RETURNING id
```

**Ejemplo**

```python
# app/catalog.py
new = insert(Product).values(sku=sku, name=name).on_conflict_do_nothing(index_elements=["sku"])
if session.scalar(new.returning(Product.id)) is None:
    raise AlreadyExists(f"There is already a product {sku}.")
```

**Cuidado:** Cuando no se insertó nada, `RETURNING` no devuelve ninguna fila, tampoco la antigua. El código debe tratar ese caso.

**Aprende:** [Datos iniciales](../../modules/m03/seed-data/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/sql-insert.html#SQL-ON-CONFLICT)

## Fixed lock order

Evita que dos peticiones se esperen una a la otra: todas bloquean las filas en el mismo orden.

**Sintaxis**

```python
for key in sorted(keys):
    lock(key)
```

**Ejemplo**

```python
# app/stock.py: North and then South, whatever the direction of the transfer
balances = {code: change_balance(session, person, sku, code, changes[code], rules.TRANSFER)[1]
            for code in sorted(changes)}
```

**Cuidado:** El orden de la petición, con el origen primero, no es un orden fijo. Dos transferencias opuestas bloquearían en órdenes opuestos.

**Aprende:** [Peticiones simultáneas](../../modules/m04/simultaneous-requests/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-DEADLOCKS)

## deadlock detected

El texto del error cuando dos transacciones se esperan una a la otra. PostgreSQL cancela una de ellas, y la otra continúa.

**Sintaxis**

```text
A locks row 1        B locks row 2
A waits for row 2    B waits for row 1
```

**Ejemplo**

```text
DeadlockDetected: deadlock detected
DETAIL:  Process 696 waits for ShareLock on transaction 2546; blocked by process 695.
Process 695 waits for ShareLock on transaction 2547; blocked by process 696.
```

**Cuidado:** En Stockhouse, la petición cancelada recibiría 503. Intentar de nuevo oculta la causa: corrige el orden de los bloqueos.

**Aprende:** [Probar peticiones simultáneas](../../modules/m06/testing-simultaneous-requests/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-DEADLOCKS)

## pg_advisory_xact_lock

Bloquea un nombre, y no una fila. Dos copias que inician las migraciones juntas las ejecutan una después de la otra.

**Sintaxis**

```sql
SELECT pg_advisory_xact_lock(NUMBER)
```

**Ejemplo**

```python
# migrations/env.py
context.execute("SELECT pg_advisory_xact_lock(hashtext('stockhouse ' || current_schema()))")
context.run_migrations()
```

**Cuidado:** Protege solo a quien pide el mismo nombre. El SQL escrito a mano pasa sin esperar.

**Aprende:** [Cuándo migrar](../../modules/m07/when-to-migrate/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/functions-admin.html#FUNCTIONS-ADVISORY-LOCKS)

## pg_blocking_pids

Dice a qué conexión está esperando otra. Úsalo cuando una petición parece detenida o en una prueba.

**Sintaxis**

```sql
SELECT pg_blocking_pids(PID)
```

**Ejemplo**

```text
SELECT pid, pg_blocking_pids(pid) AS waits_for FROM pg_stat_activity
WHERE cardinality(pg_blocking_pids(pid)) > 0

pid  waits_for
87   [86]
(1 rows)
```

**Cuidado:** Ninguna fila significa que nadie espera ahora. Un momento después la respuesta puede cambiar, así que pregunta de nuevo mientras dure el problema.

**Aprende:** [Probar peticiones simultáneas](../../modules/m06/testing-simultaneous-requests/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/functions-info.html#FUNCTIONS-INFO-SESSION)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Pasos de migración](../migration-steps/README.es.md) · [Siguiente: Comprobaciones de acceso y seguridad](../access-and-security-checks/README.es.md)
