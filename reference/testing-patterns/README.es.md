# Patrones de prueba

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Formas de probar las reglas de Stockhouse, con un PostgreSQL real donde importa.

## Risk, level, test

Elige dónde probar: el nivel más barato que puede ver el defecto. El orden es el de los riesgos.

**Sintaxis**

```text
| Risk | Level of the test | File |
```

**Ejemplo**

```text
| Two sales pass through the same units | Simultaneous requests, with a real PostgreSQL | test_simultaneous.py |
| A rule accepts what it should refuse | The rule alone, without server and database | test_rules.py |
```

**Cuidado:** Probar todo por la API crea una suite lenta que la gente deja de ejecutar. Probar solo partes aisladas nunca ve un bloqueo que falta.

**Aprende:** [Un plan de pruebas por riesgo](../../modules/m06/a-test-plan-by-risk/README.es.md) · [Documentación](https://docs.pytest.org/en/stable/explanation/anatomy.html)

## @pytest.mark.parametrize

Ejecuta la misma prueba para cada línea de una tabla, y cada línea pasa o falla sola.

**Sintaxis**

```python
@pytest.mark.parametrize(("INPUT", "EXPECTED"), [(1, 2), (3, 4)])
def test_name(INPUT, EXPECTED): ...
```

**Ejemplo**

```python
# tests/test_rules.py
@pytest.mark.parametrize(("balance", "reserved", "change", "after"), [
    (25, 0, -10, 15), (25, 0, -25, 0), (25, 20, -5, 20), (0, 0, 40, 40), (25, 25, 1, 26)])
def test_what_is_available_may_leave(balance, reserved, change, after):
    assert rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH") == after
```

**Cuidado:** Escribe el valor esperado a mano. Una fórmula copiada del código repite su error.

**Aprende:** [Probar las reglas](../../modules/m06/testing-the-rules/README.es.md) · [Documentación](https://docs.pytest.org/en/stable/how-to/parametrize.html)

## pytest.raises

Prueba que una regla rechaza y permite comprobar lo que dice el rechazo.

**Sintaxis**

```python
with pytest.raises(ERROR) as refusal:
    ...
```

**Ejemplo**

```python
# tests/test_rules.py
with pytest.raises(rules.NotEnoughUnits) as refusal:
    rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH")
assert refusal.value.extra == {"available": available}
```

**Cuidado:** También acepta las subclases del error. Con `Refusal`, cualquier rechazo pasaría, así que usa la clase exacta.

**Aprende:** [Reglas de negocio en un solo lugar](../../modules/m04/business-rules-in-one-place/README.es.md) · [Documentación](https://docs.pytest.org/en/stable/how-to/assert.html#assertions-about-expected-exceptions)

## TRUNCATE ... RESTART IDENTITY

Da a cada prueba tablas vacías, con los números empezando en 1, sin ejecutar las migraciones de nuevo.

**Sintaxis**

```sql
TRUNCATE table_name, table_name RESTART IDENTITY
```

**Ejemplo**

```python
# tests/conftest.py, shortened
names = ", ".join(table.name for table in Base.metadata.sorted_tables)
with shared_engine.begin() as connection:
    connection.execute(text(f"TRUNCATE {names} RESTART IDENTITY"))
```

**Cuidado:** Borra todo en esas tablas. La suite lo ejecuta solo en un esquema propio, nunca en los datos que cargaste.

**Aprende:** [Probar con PostgreSQL](../../modules/m06/testing-with-postgresql/README.es.md) · [Documentación](https://www.postgresql.org/docs/17/sql-truncate.html)

## Check after every test

Busca una discrepancia entre saldo e historial después de cada prueba del stock, también donde nadie lo pensó.

**Sintaxis**

```python
@pytest.fixture(autouse=True)
def name():
    yield
    assert ...
```

**Ejemplo**

```python
# tests/test_stock.py
@pytest.fixture(autouse=True)
def the_history_explains_every_balance(session):
    yield
    session.rollback()
    assert session.execute(text(DISAGREEMENTS)).all() == []
```

**Cuidado:** `autouse` vale solo en su propio archivo, o en todas partes si está en `conftest.py`. Sin `rollback`, una transacción que la prueba dejó rota haría fallar la propia comprobación.

**Aprende:** [Registrar movimientos](../../modules/m04/recording-movements/README.es.md) · [Documentación](https://docs.pytest.org/en/stable/how-to/fixtures.html#autouse-fixtures-fixtures-you-don-t-have-to-request)

## Contract test

Falla cuando el código rompe lo que `contract.json` prometió o cuando un cambio compatible no se guardó ahí.

**Sintaxis**

```python
assert breaking_changes(promised, current()) == []
assert current() == promised
```

**Ejemplo**

```text
Two breaking changes that the test plants, and what it finds
POST /transfers is gone
POST /movements 201: the field balance is gone
```

**Cuidado:** Compara la descripción, no el comportamiento. Una operación que mantiene sus campos y responde un número erróneo pasa aquí.

**Aprende:** [Probar el contrato](../../modules/m06/testing-the-contract/README.es.md) · [Documentación](https://fastapi.tiangolo.com/how-to/extending-openapi/)

## Test that holds the lock

Repite una carrera sin depender de la suerte: la prueba bloquea la fila, espera a que la petición quede bloqueada y solo entonces la libera.

**Sintaxis**

```text
1. Lock the row in the test.
2. Start the request in another thread.
3. Ask PostgreSQL whether it waits.
4. Change the row, commit and read the answer.
```

**Ejemplo**

```python
# tests/test_simultaneous.py, shortened
assert first.scalar(text("SELECT quantity " + BALANCE)) == 25
second = pool.submit(shop.post, path, json=body)
wait_for_someone_blocked(first)
first.execute(text("UPDATE balances SET quantity = 5 WHERE quantity = 25"))
```

**Cuidado:** No uses un `sleep` fijo para adivinar el momento. En una máquina lenta, la prueba pasaría o fallaría por suerte.

**Aprende:** [Probar peticiones simultáneas](../../modules/m06/testing-simultaneous-requests/README.es.md) · [Documentación](https://docs.pytest.org/en/stable/explanation/flaky.html)

## Old rows before a migration

Prueba una migración como se ejecuta en la tienda: ve a una versión antigua, inserta filas, sube y compruébalas.

**Sintaxis**

```python
command.upgrade(alembic, "OLD")
# insert rows
command.upgrade(alembic, "head")
# compare the rows
```

**Ejemplo**

```python
# tests/test_migrations.py, shortened
command.upgrade(alembic, version)
with scratch.begin() as connection:
    connection.execute(text(OLD_DATA))
command.upgrade(alembic, "head")
with scratch.connect() as connection:
    assert history(connection) == HISTORY
```

**Cuidado:** Una migración que solo pasa en tablas vacías prueba poco. Las tablas reales tienen filas que rompen la regla nueva.

**Aprende:** [Probar migraciones](../../modules/m06/testing-migrations/README.es.md) · [Documentación](https://alembic.sqlalchemy.org/en/latest/tutorial.html#running-our-first-migration)

## tools/judge.py

Planta un defecto a la vez en una copia del proyecto y ve si la suite lo nota. Nunca cambia tus archivos.

**Sintaxis**

```bash
python tools/judge.py
python tools/judge.py "PART OF THE NAME"
```

**Ejemplo**

```text
python tools/judge.py "a lock"
caught  the balance is read without a lock
        FAILED tests/test_simultaneous.py::test_a_request_waits_and_then_sees_the_new_balance[/movements-body0]
caught  the state of a reservation is read without a lock
        FAILED tests/test_simultaneous.py::test_a_reservation_is_delivered_once_by_twenty_requests
2 of 2 defects caught.
```

**Cuidado:** Un defecto detectado por la prueba equivocada no es una buena noticia. Lee el nombre de la prueba que falló.

**Aprende:** [Evaluar la suite](../../modules/m06/judging-the-suite/README.es.md) · [Documentación](https://docs.pytest.org/en/stable/reference/exit-codes.html)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Comprobaciones de acceso y seguridad](../access-and-security-checks/README.es.md) · [Siguiente: Comandos de contenedor y pipeline](../container-and-pipeline-commands/README.es.md)
