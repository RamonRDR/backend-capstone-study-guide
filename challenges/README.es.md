# Desafíos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Cada desafío empieza en una carpeta nueva, con un Stockhouse completo que tiene el problema. Ejecuta los comandos en la carpeta de la guía, con el entorno y las dos variables de tu Stockhouse. Cambia los archivos, ejecuta el verificador y solo entonces abre la solución. Tus nombres y tu texto pueden ser diferentes. Pasar el verificador no demuestra que el trabajo es perfecto.

## 1. El mismo código dos veces

**Junior** · **Dificultad:** básica · 20 minutos

Marina escribió un almacén nuevo con el código `NORTH`, que ya existe, y la pantalla dijo que el servicio falló. Una persona del equipo acababa de cambiar `add_warehouse`, porque "el código no debería comprobarse de dos maneras". Repara la función.

- Un código que ya existe se rechaza con 409 y el tipo `/problems/already-exists`.
- El rechazo no cambia nada: el almacén que ya estaba allí conserva su nombre.
- Dos almacenes pueden tener el mismo nombre, porque solo el código no se repite nunca.

```bash
python practice/exercise.py start m11/the-same-code-twice ../the-same-code-twice
```

**Archivos que cambian:** `app/catalog.py`

```bash
python practice/exercise.py check m11/the-same-code-twice ../the-same-code-twice
```

**Lecciones:** [Reglas en la base de datos](../modules/m03/rules-in-the-database/README.es.md), [La primera porción completa](../modules/m04/first-complete-slice/README.es.md), [Un solo formato de error](../modules/m02/one-error-format/README.es.md)

## 2. Lo que dejó de venderse

**Junior** · **Dificultad:** básica · 25 minutos

Marina quiere hacer una pequeña promoción con lo que está parado: "¿qué productos están en los estantes y no se vendieron desde el 25 de noviembre?". Una persona del equipo escribió la consulta, y Marina se detuvo en la primera línea: dice 50 lámparas, y ella contó 25. Repara la consulta. Devuelve tres columnas: `sku`, `quantity` y `last_sale`.

- `quantity` es la suma de las unidades de todos los almacenes. Un producto sin unidades no aparece.
- Un producto aparece cuando su última venta es anterior a `2026-11-25T00:00:00Z`, o cuando nunca se vendió.
- `last_sale` es el día de la última venta en UTC, como un texto del tipo `2026-11-20`, o `NULL` cuando no existe.
- Solo el motivo `sale` es una venta.
- Los productos que nunca se vendieron van primero. Después va la venta más antigua, y el `sku` decide un empate.

```bash
python practice/exercise.py start m11/what-stopped-selling ../what-stopped-selling
```

**Archivos que cambian:** `queries/what-stopped-selling.sql`

```bash
python practice/exercise.py check m11/what-stopped-selling ../what-stopped-selling
```

**Lecciones:** [Consultas para preguntas reales](../modules/m03/queries-for-real-questions/README.es.md), [Saldo e historial](../modules/m03/balance-and-history/README.es.md)

## 3. El estante con límite

**Junior** · **Dificultad:** intermedia · 25 minutos

La revisión de seguridad de la 1.0 dejó un punto abierto: después de muchas compras grandes, un saldo ya no cabe en su columna, y el servicio responde 500. El equipo decidió que un saldo guarda hasta 2000000000 unidades. Una persona del equipo empezó el trabajo, con un rechazo nuevo llamado `TooManyUnits`, y el límite todavía no detiene a nadie. Termínalo.

- Todo lo que dejaría un saldo por encima del límite se rechaza: una compra, una corrección o el destino de una transferencia.
- El rechazo tiene el estado 409, el tipo `/problems/too-many-units` y un campo `limit` con el número 2000000000.
- Una operación rechazada no cambia nada, en ningún lado de una transferencia.
- El último lugar se puede usar, y un almacén lleno todavía puede vender.

```bash
python practice/exercise.py start m11/the-shelf-with-a-limit ../the-shelf-with-a-limit
```

**Archivos que cambian:** `app/errors.py`, `app/rules.py`

```bash
python practice/exercise.py check m11/the-shelf-with-a-limit ../the-shelf-with-a-limit
```

**Lecciones:** [Reglas de negocio en un solo lugar](../modules/m04/business-rules-in-one-place/README.es.md), [Un solo formato de error](../modules/m02/one-error-format/README.es.md), [Limitar lo que entra](../modules/m05/limiting-input/README.es.md)

## 4. Pruebas que no notan nada

**Junior** · **Dificultad:** intermedia · 30 minutos

Alguien orgulloso de una suite verde escribió cuatro pruebas sobre transferencias. Todas pasan. También pasan cuando el servicio pierde una lámpara en el camino. Repara las pruebas, y no cambies el servicio, que está bien.

Tus pruebas deben pasar con el servicio como está, y al menos una debe fallar cuando se rompe una de estas promesas:

- Lo que sale de un almacén es exactamente lo que entra en el otro.
- `origin_balance` y `destination_balance` dicen el saldo del almacén correcto.
- El historial recibe dos líneas con el motivo `transfer`, una para cada almacén.
- Una transferencia de un almacén a sí mismo se rechaza con 422.

El verificador planta un defecto a la vez en una copia, ejecuta tu archivo y dice qué defectos no notan tus pruebas.

```bash
python practice/exercise.py start m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Archivos que cambian:** `tests/test_transfers.py`

```bash
python practice/exercise.py check m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Lecciones:** [Evaluar la suite](../modules/m06/judging-the-suite/README.es.md), [Un plan de pruebas por riesgo](../modules/m06/a-test-plan-by-risk/README.es.md), [Transferencias y transacciones](../modules/m04/transfers-and-transactions/README.es.md)

## 5. El historial de un almacén

**Mid-level** · **Dificultad:** intermedia · 30 minutos

`GET /products/{sku}/movements` recibió un parámetro opcional, `warehouse`. Funciona en la máquina de quien lo escribió. En la tienda, la pantalla del Norte se abre vacía, aunque el Norte vendió lámparas la semana pasada, y un botón "página siguiente" espera debajo de la página vacía. Repara la lista.

- Con `warehouse`, cada página trae solo movimientos de ese almacén, del más nuevo al más antiguo. Cada página viene llena hasta la última, y `next` es `null` en la última.
- Un cliente que sigue `next` con el mismo `warehouse` lee cada movimiento una vez.
- Un almacén que existe y no tiene movimientos da una lista vacía. Un código que no existe es un 404.
- Un código con un formato incorrecto, como `north`, es un 422, como en las otras operaciones.
- Sin el parámetro, nada cambia.
- `contract.json` promete el parámetro nuevo. Cuando el código esté listo, guarda la promesa con `python tools/contract.py save`.

```bash
python practice/exercise.py start m11/the-history-of-one-warehouse ../the-history-of-one-warehouse
```

**Archivos que cambian:** `app/catalog.py`, `app/routes.py`, `contract.json`

```bash
python practice/exercise.py check m11/the-history-of-one-warehouse ../the-history-of-one-warehouse
```

**Lecciones:** [Listas e informes](../modules/m04/lists-and-reports/README.es.md), [Contrato y compatibilidad](../modules/m02/contract-and-compatibility/README.es.md), [Probar el contrato](../modules/m06/testing-the-contract/README.es.md)

## 6. La contraseña olvidada

**Mid-level** · **Dificultad:** intermedia · 30 minutos

Ana olvidó la contraseña, y en la 1.0 una cuenta así no se puede recuperar. El comando `python -m app.users password ana` ahora existe: lee la contraseña nueva como lo hace `add` y llama a `change_password(engine, username, password)`. Funcionó en el primer intento, y alguien quiere entregarlo hoy. Revisa la función como si alguien hubiera robado la contraseña antigua de Ana, y repárala.

- Después del cambio, la contraseña nueva abre y la antigua no.
- Todo token que esa persona ya tenía deja de funcionar. Las otras personas no notan nada.
- Una contraseña con menos de 12 caracteres y un nombre que no existe se rechazan como rechaza `add`, con `SystemExit`, y nada cambia.
- La contraseña de una persona desactivada puede cambiar, y la persona sigue desactivada.

```bash
python practice/exercise.py start m11/the-forgotten-password ../the-forgotten-password
```

**Archivos que cambian:** `app/users.py`

```bash
python practice/exercise.py check m11/the-forgotten-password ../the-forgotten-password
```

**Lecciones:** [Añadir inicio de sesión al servicio](../modules/m05/adding-login/README.es.md), [Secretos del servicio](../modules/m05/secrets-of-the-service/README.es.md), [Cerrar la versión 1.0.0](../modules/m08/closing-version-one/README.es.md)

## 7. La segunda entrega

**Mid-level** · **Dificultad:** intermedia · 35 minutos

Una caja envía "entregar", la conexión se corta, y la caja envía "entregar" otra vez. En la 1.0 la segunda respuesta es 409, y quien vende cree que algo salió mal. El equipo quiere que una repetición dé la misma respuesta buena, para liberar y para entregar. Alguien cambió `close_reservation`, y ahora la respuesta es buena y las existencias no: las lámparas salen dos veces. Repara la función.

- La misma acción sobre una reserva que ya está en ese estado responde 200, con el mismo cuerpo que la primera vez.
- Las existencias cambian una vez, el historial recibe una línea, y la reserva guarda a la persona que realmente la cerró.
- La otra acción se sigue rechazando con 409 y el `state`: lo que se liberó no se puede entregar.
- Todo esto también es verdad cuando dos peticiones llegan juntas.

Dos pruebas antiguas de la suite, sobre una reserva que se cierra una vez y sobre veinte entregas, todavía piden 409 en una repetición. Describen la decisión antigua, así que es correcto que fallen.

```bash
python practice/exercise.py start m11/the-second-delivery ../the-second-delivery
```

**Archivos que cambian:** `app/stock.py`

```bash
python practice/exercise.py check m11/the-second-delivery ../the-second-delivery
```

**Lecciones:** [Reservas](../modules/m04/reservations/README.es.md), [Reintentos seguros](../modules/m04/safe-retries/README.es.md), [Peticiones simultáneas](../modules/m04/simultaneous-requests/README.es.md), [Probar peticiones simultáneas](../modules/m06/testing-simultaneous-requests/README.es.md)

## 8. Contar el estante

**Mid-level** · **Dificultad:** intermedia · 40 minutos

Una vez al mes Marina cuenta los estantes. Mira la pantalla, camina hasta el estante, cuenta, vuelve y escribe lo que encontró. El mes pasado hubo una venta mientras contaba, y el recuento la borró. La función es `record_count(engine, person, sku, warehouse, counted, seen)`, donde `seen` es el saldo que estaba en la pantalla cuando empezó. Repárala, y crea el rechazo `BalanceChanged` junto a los otros. La ruta viene después, en otra issue.

- Cuando el saldo todavía es `seen`, la diferencia se convierte en un movimiento `correction`, con quien lo hizo. La función devuelve `sku`, `warehouse`, `change` y `balance`.
- Cuando el saldo ya no es `seen`, lanza `BalanceChanged`, cuyo `extra` lleva solo `balance`, con el número de ahora. Nada cambia. Esto también es verdad para una venta que termina mientras el recuento la espera.
- Cuando el recuento es igual al saldo, `change` es 0 y no se registra nada.
- Un estante que nunca tuvo el producto se puede contar, con `seen` igual a 0.
- Como en cualquier corrección, solo un gerente puede hacerlo, y las unidades reservadas no pueden desaparecer: el rechazo es `NotEnoughUnits`.
- Un recuento negativo es un `InvalidRequest` sobre el campo `counted`.

```bash
python practice/exercise.py start m11/counting-the-shelf ../counting-the-shelf
```

**Archivos que cambian:** `app/rules.py`, `app/stock.py`

```bash
python practice/exercise.py check m11/counting-the-shelf ../counting-the-shelf
```

**Lecciones:** [Peticiones simultáneas](../modules/m04/simultaneous-requests/README.es.md), [Reglas de negocio en un solo lugar](../modules/m04/business-rules-in-one-place/README.es.md), [Saldo e historial](../modules/m03/balance-and-history/README.es.md), [Permiso en cada operación](../modules/m05/permission-on-each-operation/README.es.md)

## 9. Un pedido con muchas líneas

**Senior** · **Dificultad:** avanzada · 40 minutos

Un cliente compra lámparas, cables e interruptores en un solo pedido. Hoy la función `sell_order(engine, person, warehouse, lines, key=None)` vende línea por línea, y un pedido se detuvo a la mitad: las lámparas salieron, y los cables se rechazaron. Cada línea es un diccionario con `sku` y `quantity`. Escribe la función de nuevo, usando lo que el módulo ya tiene. La ruta viene después.

- Se venden todas las líneas, o ninguna. El rechazo de una línea es el rechazo del pedido, con las mismas excepciones de una venta.
- Las líneas con el mismo producto son una venta, con un movimiento para la suma.
- La respuesta tiene `warehouse` y `lines`. Cada elemento tiene `sku`, `quantity` y `balance`, y los elementos van en el orden del `sku`.
- `key` funciona como en las otras operaciones. Los mismos productos y cantidades en otro orden de líneas son la misma petición.
- Un pedido sin líneas es un `InvalidRequest` sobre el campo `lines`, y cada línea necesita al menos 1 unidad.
- Las filas se bloquean en el orden del `sku`, sea cual sea el orden de la petición, para que dos pedidos nunca se esperen el uno al otro.

```bash
python practice/exercise.py start m11/an-order-with-many-lines ../an-order-with-many-lines
```

**Archivos que cambian:** `app/stock.py`

```bash
python practice/exercise.py check m11/an-order-with-many-lines ../an-order-with-many-lines
```

**Lecciones:** [Transferencias y transacciones](../modules/m04/transfers-and-transactions/README.es.md), [Reintentos seguros](../modules/m04/safe-retries/README.es.md), [Peticiones simultáneas](../modules/m04/simultaneous-requests/README.es.md)

## 10. Productos sin nombre

**Senior** · **Dificultad:** avanzada · 40 minutos

Algunos productos imprimen una etiqueta sin nombre: el nombre está vacío o tiene solo espacios. El equipo quiere que la base de datos los rechace de ahora en adelante, con una restricción llamada `products_name_has_text`. La migración 0005 está escrita, y pasa en una base de datos vacía. En una copia de la real, perdió productos y cambió nombres que estaban bien. Repara la migración, y cierra la puerta por la que entran esos nombres.

- Ningún producto desaparece, con o sin historial.
- Un producto cuyo nombre está vacío o tiene solo espacios recibe su propio `sku` como nombre.
- Todos los demás nombres quedan exactamente como alguien los escribió, también con espacios en los extremos.
- Después de la migración, la base de datos rechaza un nombre vacío y un nombre hecho solo de espacios.
- Volver a la 0004 quita la regla y no cambia ningún nombre.
- `POST /products` responde 422 para un nombre así y señala el campo `name`. Un producto con un nombre normal entra como antes.

```bash
python practice/exercise.py start m11/products-without-a-name ../products-without-a-name
```

**Archivos que cambian:** `app/schemas.py`, `migrations/versions/0005_products_have_a_name.py`

```bash
python practice/exercise.py check m11/products-without-a-name ../products-without-a-name
```

**Lecciones:** [Probar migraciones](../modules/m06/testing-migrations/README.es.md), [Reglas en la base de datos](../modules/m03/rules-in-the-database/README.es.md), [Cuándo migrar](../modules/m07/when-to-migrate/README.es.md), [Limitar lo que entra](../modules/m05/limiting-input/README.es.md)

## 11. Esperar con un límite

**Senior** · **Dificultad:** avanzada · 45 minutos

Alguien abrió una transacción a mano, bloqueó un saldo y se fue a comer. Cada venta de ese producto quedó esperando, con una conexión cada una, hasta que ya nada respondía. El equipo quiere un límite para el tiempo que una petición espera un bloqueo, en la configuración `STOCKHOUSE_LOCK_SECONDS`. El código existe, y no sobrevive a un día normal: el límite desaparece después de la primera petición rechazada, se acepta un valor extraño, y una migración se rindió mientras esperaba su turno. Repara la configuración y `build_engine(url, lock_seconds=None)`.

- `Settings` tiene el campo `lock_seconds`. El valor es un número entero de 1 a 60, y es 5 cuando falta la variable.
- Cualquier otro valor, también un texto vacío, detiene el servicio en el arranque con un `RuntimeError` que nombra la variable.
- Una petición que espera más que el límite responde 503, con el tipo `/problems/unavailable`, y no cambia nada.
- El límite vale en cada transacción, también después de una que se deshizo.
- La dirección puede tener ya `options`, como la de las pruebas. Siguen funcionando.
- `build_engine(url)`, que usan las migraciones, no tiene un límite propio.

```bash
python practice/exercise.py start m11/waiting-with-a-limit ../waiting-with-a-limit
```

**Archivos que cambian:** `app/database.py`, `app/settings.py`

```bash
python practice/exercise.py check m11/waiting-with-a-limit ../waiting-with-a-limit
```

**Lecciones:** [Configuración por entorno](../modules/m07/configuration-per-environment/README.es.md), [Peticiones simultáneas](../modules/m04/simultaneous-requests/README.es.md), [Cuándo migrar](../modules/m07/when-to-migrate/README.es.md), [Diagnosticar un fallo](../modules/m08/diagnosing-a-failure/README.es.md)

## 12. Causas en el log

**Senior** · **Dificultad:** avanzada · 40 minutos

Después de una mala mañana, el log tiene miles de líneas, y Marina pregunta a cuántas personas detuvo el problema y por qué. `causes(lines)` recibe las líneas del log y devuelve un diccionario por cada causa. Funciona con una petición a la vez. Con el archivo de la mañana real se detiene, y cuando no se detiene, culpa a la causa equivocada. Repárala.

- Un fallo es una línea `request` con un estado de 500 en adelante. Un rechazo no es un fallo.
- La causa viene de la línea con el mismo número en `request`: para `defect`, el texto `KeyError at routes.py:98` une `error` y `where`; para `database unavailable`, es el `reason`. Cuando no hay una línea así, la causa es `status 503`, con el estado real.
- Cada diccionario tiene `cause`, `requests`, `people` (cuántos valores distintos de `user`), `routes` (en orden, cada una una vez), `first` y `last` (el `time` más antiguo y el más nuevo de esas peticiones).
- La causa con más peticiones va primero, y el `first` más antiguo decide un empate.
- El archivo une la salida de varias copias, así que las peticiones están mezcladas y las líneas pueden estar en cualquier orden. Las líneas que el servicio no escribió se ignoran.

```bash
python practice/exercise.py start m11/causes-in-the-log ../causes-in-the-log
```

**Archivos que cambian:** `tools/causes.py`

```bash
python practice/exercise.py check m11/causes-in-the-log ../causes-in-the-log
```

**Lecciones:** [Logs que responden preguntas](../modules/m08/logs-that-answer-questions/README.es.md), [Diagnosticar un fallo](../modules/m08/diagnosing-a-failure/README.es.md)

---

[Guía](../docs/localized/README.es.md) · [Respuestas](../challenges/answers/README.es.md)
