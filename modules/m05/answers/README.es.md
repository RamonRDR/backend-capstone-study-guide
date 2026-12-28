# M05: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Quién puede hacer qué

1. `POST /movements`. Una compra, una venta y una corrección usan la misma dirección, y el permiso depende del `reason` en el cuerpo. Tenlo presente: una comprobación que mira solo la ruta no puede decidirlo.

2. Una buena tabla, después de las respuestas de Marina:

| Operación | Sin sesión | `seller` | `manager` | Quién decidió |
|---|---|---|---|---|
| `GET /health`, `GET /ready` | Sí | Sí | Sí | El equipo: quien vigila el servicio no tiene contraseña |
| Iniciar sesión | Sí | Sí | Sí | El equipo |
| Cerrar sesión | No | Sí | Sí | El equipo |
| Leer productos, saldos, movimientos y reservas | No | Sí | Sí | Marina |
| Ver quién hizo cada movimiento | No | No | Sí | Marina: quien vende no necesita ver quién corrigió |
| Compra, venta, transferencia, reserva | No | Sí | Sí | Marina |
| Registrar una corrección | No | No | Sí | Marina: "solo gerentes" |
| Liberar o entregar la reserva de otra persona | No | Sí | Sí | Nadie, hasta la segunda pregunta de abajo |
| Añadir un producto o almacén | No | No | Sí | Nadie, hasta la primera pregunta de abajo |
| Dar de alta o desactivar a una persona | No | No | No | El equipo: solo con un comando, en la máquina del servicio |

3. Dos preguntas con un caso concreto, y lo que respondió Marina:

- "Llega una caja con una lámpara que no está en el sistema. ¿Quien está en el mostrador puede añadirla?" La respuesta: "No, solo gerentes. Dos personas crearían la misma lámpara dos veces."
- "Ana apartó 10 lámparas y está almorzando. Llega el cliente. ¿Puede entregarlas otra persona?" La respuesta: "Sí. El cliente no elige quién está en el mostrador."

Tu tabla es buena si cada operación del contrato tiene una fila, ninguna celda está vacía, ninguna suposición aparece como decisión de Marina y cada pregunta se puede responder sin saber qué es una API.

[Volver a la lección](../who-may-do-what/README.es.md)

## Añadir inicio de sesión al servicio

1. y 2. Medido en Linux, antes y después de la simplificación:

```text
ana: 190 ms, nobody: 190 ms
ana: 187 ms, nobody: 4 ms
```

El texto es idéntico, y el reloj cuenta qué nombres existen. Todas las pruebas siguen pasando, porque comparan el texto y no el tiempo. Una prueba de tiempo fallaría de vez en cuando en una máquina ocupada, así que la protección aquí es el comentario sobre `NOBODY`: explica la línea extraña a la próxima persona que quiera simplificarla.

3. Un ejemplo, resumido: "Necesitamos saber quién llama, las contraseñas deben resistir una copia de la base de datos, y quien se va debe perder el acceso el mismo día. Para la contraseña comparamos SHA-256, demasiado rápido, Argon2id, que pide una dependencia, y scrypt, que elegimos. Para el token comparamos uno firmado con uno aleatorio en una tabla, y elegimos la tabla. Cada petición hace una consulta más, y cada inicio de sesión tarda unos 0,2 segundos y 16 MiB. Si un segundo servicio necesita reconocer a las mismas personas, miramos otra vez los tokens firmados."

Una buena página nombra el requisito detrás de cada elección, una opción rechazada con su ventaja real, un costo que aceptas y qué reabriría la decisión.

[Volver a la lección](../adding-login/README.es.md)

## Permiso en cada operación

1. Falla y nombra la ruta:

```text
E                   AssertionError: ('get', '/sold')
E                   assert 200 == 401
```

2. No. La ruta está cerrada, pero la cuenta da 13 y no 12:

```text
E       assert 13 == 12
```

El número está ahí por dos motivos. Si el bucle no encontrara ninguna operación, la prueba pasaría sin intentar nada. Y quien añade una ruta debe detenerse, abrir `docs/roles.md`, decidir quién puede usarla y solo entonces cambiar el número.

3. Todo pasa, y la ruta está abierta: la prueba solo ve lo que muestra el contrato. Una forma de cerrar el hueco es rechazar rutas ocultas, en un archivo nuevo, `tests/test_routes.py`:

```python
from app.routes import private, public


def test_no_route_is_hidden_from_the_contract():
    assert [route.path for route in [*public.routes, *private.routes] if not route.include_in_schema] == []
```

Con la ruta oculta, la lista es `['/sold']` y la prueba falla. El hito no tiene esta prueba. Si la guardas, tus totales en las próximas lecciones tienen una prueba más. Todavía no ve una ruta oculta escrita directamente en `app/main.py`. Ninguna prueba lo encuentra todo, así que anota lo que la tuya no ve.

[Volver a la lección](../permission-on-each-operation/README.es.md)

## Limitar lo que entra

1. Las cuatro respuestas:

| Petición | Estado | Quién rechaza |
|---|---|---|
| marina compra 0 | 422, "The quantity must be at least 1." | `rules.py` |
| marina compra 2000000 | 422, "Input should be less than or equal to 1000000" | `schemas.py` |
| `sku=lamp-e27` | 422, el patrón del código | `schemas.py` |
| Sin sesión, `discount=5` | 401 | El inicio de sesión |

En el último caso, quien no tiene token no descubre nada sobre los campos. Un cuerpo demasiado grande es distinto: recibe 413 incluso sin token, porque su tamaño se comprueba antes que todo.

2. "Al menos 1" viene del negocio y depende del motivo: una corrección puede ser negativa. La regla necesita ese conocimiento y debe valer para cualquier puerta, no solo HTTP. "Como máximo 1000000" es una protección del servicio contra valores absurdos. Si un día Marina pide un número mayor, solo cambia el límite.

3. Ningún límite lo impide: el texto es corto y solo tiene caracteres normales. La respuesta es 201, y ahora hay datos personales en la base de datos. El contrato pide el número de un pedido, pero solo en una descripción. Si los pedidos de Lumen siguen un formato, como `ORDER-7`, pregunta a Marina y conviértelo en un patrón. Si no, explícalo al equipo y revisa la columna de vez en cuando. Un límite de forma no puede juzgar el significado de un texto.

[Volver a la lección](../limiting-input/README.es.md)

## Secretos del servicio

1. La encuentra `test_no_secret_is_kept_or_logged`. El objeto `body` escribe todos sus campos cuando se convierte en texto, y la contraseña es uno de ellos.
2. La encuentra `test_a_wrong_body_does_not_come_back`: el `4711` vuelve en la respuesta.
3. No se encuentra. `caplog` solo ve lo que pasa por `logging`, y `print` escribe directamente en la terminal. Esta prueba mira los dos lugares:

```python
import logging

from tests.test_access import log_in


def test_no_secret_is_printed(shop, caplog, capsys):
    caplog.set_level(logging.DEBUG)
    token = log_in(shop).json()["token"]
    shown = caplog.text + "".join(capsys.readouterr())
    assert "practice-only" not in shown and token not in shown
```

El hito no la tiene, así que guarda la tuya. Con ella, la suite tiene 141 pruebas.

El comando falla porque el nombre tiene 50 letras y la columna guarda 40. SQLAlchemy pone los valores de la sentencia SQL en el error, y entre ellos están el salt y el hash de la contraseña nueva (acortados aquí):

```text
[parameters: {'username': 'aaaaaaaaaaaa...', 'password': '619aebf27c4a5198...$4d7c40854ec0ab5c...', 'role': 'seller'}]
```

El hash no es la contraseña, pero permite que alguien pruebe intentos en su propia máquina, sin tu servicio. Un error inesperado de la base de datos dentro del servicio escribe el mismo tipo de línea en el log. En `app/database.py`, añade [hide_parameters](https://docs.sqlalchemy.org/en/21/core/engines.html):

```python
    # hide_parameters keeps the values of a failed statement, such as the hash of a password, out of the error.
    return create_engine(url, pool_pre_ping=True, hide_parameters=True, connect_args={"connect_timeout": 3})
```

El final del error ahora dice:

```text
[SQL parameters hidden due to hide_parameters=True]
```

El costo es un log que dice qué sentencia SQL falló, pero no con qué valores. El hito 0.4 también tiene este argumento, y una de las pruebas que copias en la próxima lección lo necesita.

[Volver a la lección](../secrets-of-the-service/README.es.md)

## Registrar quién lo hizo

1. El primer comando es rechazado, y la transacción también devuelve los tokens:

```text
error: update or delete on table "users" violates foreign key constraint "movements_user_id_fk" on table "movements"
DETAIL:  Key (id)=(2) is still referenced from table "movements".
```

El segundo responde `Done.` Ana ya no puede iniciar sesión, los tokens abiertos de esa cuenta dejan de valer al instante, y `by` todavía muestra `ana` en la venta. La persona se va, y lo que hizo queda. Por eso la fila se desactiva y nunca se borra.

2. En esta ejecución, marina hizo las correcciones 10 y 11 antes de que el servicio registrara nombres:

```text
id  change  username
3   -3
8   -5
9   5
10  -1
11  1
16  -1      marina
(6 rows)
```

No lo rellenes. El valor de la columna es que solo el servicio la escribe, a partir de un token. Si un nombre se escribió a mano, de memoria, nadie puede distinguir ya los demás. Si la información importa, escríbela en una nota, con la fuente y la fecha. Si decides rellenarlo de todos modos, necesitas una segunda columna que diga de dónde vino el nombre.

3. El servicio se detiene entre las dos transacciones: las existencias cambiaron, y no se registró ninguna autoría. O la segunda transacción falla, el cliente recibe un error y envía la petición otra vez sin una clave: hay dos cambios y una autoría. En los dos casos, el movimiento que más importa, el extraño, es el que queda sin nombre. Una tabla separada es posible si la escribe la misma transacción.

[Volver a la lección](../who-did-it/README.es.md)

## Revisión básica de seguridad

1. Un ejemplo de la parte protegida, resumido:

| Riesgo | Qué lo impide | Prueba |
|---|---|---|
| Cambiar las existencias sin iniciar sesión | El router privado | `test_no_operation_is_open_by_accident` |
| Alguien que vende oculta una pérdida con una corrección | La regla del rol y la autoría de cada movimiento | `test_only_a_manager` |
| Una copia robada de la base de datos | Contraseñas con scrypt, tokens solo como hash | `test_no_secret_is_kept_or_logged` |
| Un token robado | Deja de valer después de una hora, al cerrar sesión o cuando la persona es desactivada | `test_an_old_token_and_a_disabled_person_stop_working` |

Y la parte abierta, en orden de riesgo:

| Riesgo | Hoy | Cuándo resolverlo |
|---|---|---|
| Intentos sin límite | Cada uno es lento, nada los cuenta, y muchos juntos retrasan a todos | Antes de que alguien de fuera de la tienda alcance el servicio |
| El tráfico no está cifrado | El servicio habla HTTP y escucha solo en esta máquina | Antes de que salga de esta máquina: un proxy con HTTPS delante |
| Las personas de ejemplo tienen una contraseña pública | `python -m app.seed` las crea | Antes de los datos reales: nunca las cargues ahí, o desactiva las dos |
| El límite de la columna | Guarda hasta 2147483647. Después de unas dos mil compras de un millón de unidades, la siguiente responde 500 | Cuando un producto se acerque |
| `/docs` y `/openapi.json` son públicos | Muestran qué operaciones existen, y ningún dato | Aceptado: la protección no depende de ocultarlos |

Quizá encontraste más. Un ejemplo pequeño, que también está en `docs/security.md` del hito: `python -m app.users add Bruno seller` responde `Done.`, pero el inicio de sesión solo acepta minúsculas, así que Bruno nunca puede entrar. No abre ninguna puerta, pero hace perder una tarde. Una buena revisión también anota este tipo de hallazgo, al final.

2. Sí. En tu máquina, todos los puntos abiertos pueden esperar. En la tienda, el tráfico y las personas de ejemplo pasan arriba, antes del primer día: cualquiera en la red podría leer una contraseña o entrar como marina con la contraseña pública. Los intentos vienen después, porque alguien del propio equipo también puede probar. La columna queda cerca del final.

Una buena revisión nombra una prueba para cada protección, admite al menos un punto abierto incómodo, dice qué ocurre hoy y no lo que está planeado, y tiene un orden que puedes defender.

3. Todas las pruebas pasan, y el verificador no encuentra nada mal:

```text
Milestone 0.4, database running: 0 problem(s).
```

La comparación nombra solo lo que cambiaste a propósito, como los espacios alrededor de la dirección, de M00, además de las carpetas `__pycache__`. Si el verificador pregunta "Did you run python -m app.seed?", mira si Ana está activa otra vez.

[Volver a la lección](../basic-security-review/README.es.md)
