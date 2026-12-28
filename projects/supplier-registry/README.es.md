# Supplier Registry

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Añadir proveedores a Stockhouse, de la tabla a la ruta probada.

**Nivel:** Junior · **Tiempo:** 4-6 horas · **Antes:** [Limitar lo que entra](../../modules/m05/limiting-input/README.es.md), [Probar con PostgreSQL](../../modules/m06/testing-with-postgresql/README.es.md)

## Contexto

Marina escribe: "Los contactos de nuestros proveedores están en tres cuadernos y un teléfono. Cuando se acaban las lámparas, pierdo media hora buscando el correo de la fábrica. Quiero una sola lista: un código corto, el nombre y el correo para pedidos. Los vendedores pueden consultarla, pero solo los gerentes la cambian. Una cosa más: la fábrica del norte y la del sur son dos proveedores con el mismo correo."

Tú llevas esto de la tabla a la ruta probada, sin ayuda. Stockhouse ya hace algo parecido con productos y almacenes. Parte del trabajo es encontrar qué puedes reutilizar y notar en qué es distinto un proveedor.

## Requisitos

1. Una migración después de `0004` crea la tabla `suppliers`, con `id`, `code`, `name` y `email`. La clase `Supplier` en `app/models.py` la describe. Ninguna columna puede quedar vacía, y `downgrade` elimina la tabla.

2. El `code` sigue la regla de un almacén: letras mayúsculas, números y guiones simples, hasta 20 caracteres. Nunca se repite. La propia base de datos rechaza un código repetido y un código con otro formato, también cuando alguien escribe SQL.

3. El `email` tiene una `@` con algo a cada lado, ningún espacio y hasta 254 caracteres. El `name` sigue la regla de los demás nombres. Un campo desconocido se rechaza.

4. `POST /suppliers` recibe `code`, `name` y `email`, y responde 201 con los mismos tres campos. Solo un gerente puede usarlo. Un código repetido recibe 409, `/problems/already-exists`, y no cambia nada, también cuando dos peticiones iguales llegan juntas.

5. `GET /suppliers/{code}` responde un proveedor, o 404. `GET /suppliers` responde `items` y `next` en el orden de los códigos, con `after` y `limit` como en `GET /products`. Cualquier persona que inició sesión puede leer.

6. Tus pruebas están en `tests/test_suppliers.py`. Detectan cuando la página siguiente nunca llega, cuando un vendedor puede registrar y cuando un campo desconocido se ignora.

7. Nada de lo que prometió 1.0 se rompe. Actualiza `contract.json` con `python tools/contract.py save` y el número de operaciones cerradas en `tests/test_access.py`, y deja toda la suite pasando.

## Inicio

En una terminal con el entorno y las dos variables de tu Stockhouse, desde la carpeta de la guía:

```bash
python practice/exercise.py start m09/supplier-registry ../supplier-registry
cd ../supplier-registry
git init
git add -A
git commit -m "chore: start the project"
```

Para probarlo a mano, da al proyecto un esquema propio, como hiciste con `lab` en [Reglas en la base de datos](../../modules/m03/rules-in-the-database/README.es.md), para que sus migraciones nunca lleguen a los datos de tu `my-stockhouse`. En Bash:

```bash
python tools/sql.py "CREATE SCHEMA suppliers"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dsuppliers"
python -m alembic upgrade head
python -m app.seed
```

En PowerShell, la segunda línea es `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dsuppliers"`. Copia `call.py` de tu `my-stockhouse` para enviar peticiones. Cuando quieras comprobar tu trabajo, vuelve a la carpeta de la guía:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/supplier-registry ../supplier-registry
```

La primera prueba ya existe, en [tests/test_suppliers.py](../../practice/m09/supplier-registry/start/tests/test_suppliers.py), y la mayoría de las otras faltan a propósito. Una buena primera porción es el camino más pequeño que un gerente puede usar: la tabla, una función, una ruta y esa prueba. Después añade un requisito a la vez.

## Qué ve el verificador

Ejecuta pruebas fijas en una copia de tu carpeta: las rutas, los rechazos con el nombre del campo equivocado, las páginas, la tabla, la migración hacia abajo y hacia arriba, y dos peticiones iguales cuyo orden decide la prueba. Después ejecuta `tests/test_suppliers.py` y planta tres defectos en código compartido para ver si tus pruebas los detectan. Busca el texto de `page` en `app/catalog.py`, `check_manager` en `app/rules.py` y `Body` en `app/schemas.py`, así que usa los tres y déjalos como están.

No ve si copiaste una regla en lugar de reutilizarla, si los nombres de tus pruebas explican algo o si `docs/api.md` todavía dice la verdad. Para eso está la rúbrica. Abre la [solución](solution/README.es.md) solo después de usarla.

## Rúbrica

| Punto | 0: falta | 1: con huecos | 2: sólido |
|---|---|---|---|
| Reutilización | La regla del código está escrita otra vez en varios lugares | El formato se reutiliza, y la paginación es una copia | `Code`, `Name` y `page` se usan, y solo el correo es nuevo |
| Protección de los datos | Solo la API comprueba | La base de datos comprueba, y una repetición simultánea responde 500 | La base de datos decide, y el código convierte su rechazo en 409 |
| Pruebas | Solo el camino feliz | También los rechazos, y una comprueba varias reglas a la vez | Cada nombre dice una regla, y viste fallar cada prueba una vez |
| Entrega | Un commit con todo | Commits pequeños, y documentos de 1.0 | Commits por porción, y `docs/api.md`, `docs/roles.md` y `docs/domain.md` actualizados |

## Extensiones

1. Un proveedor cambia de correo. ¿Qué operación añades, quién puede usarla y qué se pierde si solo sobrescribes el valor?
2. Marina quiere saber qué proveedor vende cada producto. Un producto puede tener dos proveedores. Dibuja las tablas antes de escribir nada.
3. Alguien escribe `Orders@BrightCo.example` y después `orders@brightco.example`. ¿Es la misma dirección? Decide qué guardar.

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Siguiente: Low Stock Report](../low-stock-report/README.es.md)
