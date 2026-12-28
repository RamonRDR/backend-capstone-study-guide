# M08: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Logs que responden preguntas

1. Un buen conjunto de decisiones:

| Campo | Decisión | Motivo |
|---|---|---|
| Cuerpo | No | En el inicio de sesión, el cuerpo tiene la contraseña |
| `reference` | No | Debería ser el número de un pedido, pero un día alguien escribe el nombre de un cliente |
| `sku` | Posible | No identifica a nadie. Stockhouse lo deja fuera hasta que una pregunta real lo necesite |
| Nombre de usuario | No | El `id` basta para encontrar a la persona, y solo para quien puede leer la tabla |
| `type` | Posible | Lo escribe el servicio, no el cliente, y separa los rechazos que comparten el 409 |

Los dos "posibles" son elecciones. Tu respuesta es buena si hace dos preguntas: ¿el cliente puede poner cualquier cosa en este campo, y qué pregunta respondería?

2. Puedes decir: eran las 08:17:59 UTC, fue la cuenta de Ana, `POST /movements` fue rechazado con 409, y el servicio estaba funcionando. No puedes decir qué producto ni cuántas unidades, ni cuál de los rechazos con 409 fue. La base de datos tampoco lo sabe, porque una venta rechazada no deja fila. Solo la respuesta que Ana vio lo tenía. En una venta aceptada, la hora y el usuario encuentran la fila en `movements`, con el producto y la cantidad.

3. La búsqueda encuentra dos peticiones distintas con un solo número, así que el número no identifica nada. El cliente también podría escribir un correo ahí, y entraría en el log. `test_the_number_is_ours_and_never_repeats` falla. En esta ejecución (acortado):

```text
{"time": "2026-12-28T08:18:28.880+00:00", ... "request": "9f2c41d07be35a18", "method": "GET", "route": "/products", "status": 401, "ms": 5}
{"time": "2026-12-28T08:18:28.888+00:00", ... "request": "9f2c41d07be35a18", "method": "GET", "status": 404, "ms": 1}
```

La segunda línea no tiene `route`, porque la dirección no existe, y el log no copia lo que alguien inventó.

4. El juez dice `caught`. Un buen registro nombra la alternativa que rechazaste, como mantener el log de uvicorn, y admite el costo: algunas preguntas no tienen respuesta en el log. El de la guía, en inglés, es el [0010](../../../stockhouse/1.0/docs/decisions/0010-one-line-for-each-request.md).

[Volver a la lección](../logs-that-answer-questions/README.es.md)

## Diagnosticar un fallo

1. La capa es la migración. El inicio de sesión responde 500, lo que parece un defecto del código, y el log está de acuerdo:

```json
{"time": "2026-12-28T08:18:44.426+00:00", "level": "error", "event": "defect", "request": "cf8d847148250313", "error": "ProgrammingError", "where": "routes.py:63 > access.py:51"}
```

Pero quien sigue el orden nunca abre `access.py`. La segunda pregunta ya respondió:

```text
503 {"status":"database not migrated"} 092a846b98122931
```

Lo primero: comprobar que la dirección apunta a la base de datos que crees. Después mirar por qué no se ejecutó la migración, antes de ejecutarla. Una base de datos vacía en el lugar de la verdadera tiene el mismo síntoma, y migrarla solo ocultaría el error.

2. La capa es la regla. Todo está sano, y el log tiene una línea con 409 y el nivel `info`: para el servicio, nada está mal. La evidencia está en la respuesta, que se contradice:

```text
409 {"type":"/problems/not-enough-units","title":"Not enough units","status":409,"detail":"65 units of CABLE-10 are available in NORTH.","available":65} 63f6368ebea7be18
```

Lo primero: comparar con `docs/acceptance.md`. "Norte tiene 25 lámparas, retirar 25: aceptado". El rechazo está mal, así que es un defecto, y `test_the_last_unit_can_be_sold` también falla. Ningún log encuentra este tipo de fallo. Una persona sí.

3. La capa es la petición: ready responde 200, y una operación responde 500 para un producto. El número de la respuesta encuentra la línea, con tus propios números de línea:

```json
{"time": "2026-12-28T08:19:06.354+00:00", "level": "error", "event": "defect", "request": "d3419d7cd1c0ad26", "error": "IndexError", "where": "routes.py:98 > catalog.py:88 > catalog.py:45"}
```

Lo primero: preguntar qué tienen los interruptores de distinto a las lámparas. No tienen movimientos, así que la lista está vacía y no tiene último elemento. La línea 45 es el lugar, y "una lista vacía" es la causa. Ahora, y solo ahora, abre el código y escribe la prueba.

Tus notas son buenas si otra persona podría llegar a la misma capa con ellas, y si ninguna línea empieza con "creo que".

[Volver a la lección](../diagnosing-a-failure/README.es.md)

## De una issue a la corrección

1. No es un defecto nuevo. El final de la prueba antigua usaba un nombre de 41 letras para que PostgreSQL lo rechazara, y comprobaba que el error no muestra el hash de la contraseña. Ahora el comando rechaza el nombre antes de que la base de datos lo vea. La protección del hash sigue siendo necesaria, así que la prueba va directo a la base de datos. Importa `transaction` de `app.database` y cambia el final:

```python
    with pytest.raises(DataError) as error, transaction(engine) as session:  # the name is too long for the column
        session.add(User(username="a" * 41, role="seller", password=access.hash_password("a long enough one")))
    assert "$" not in str(error.value)  # it separates the salt from the hash
```

```text
204 passed in 14.93s
```

Tu número es mayor si conservaste pruebas propias. Borrar las líneas viejas también dejaría la suite en verde, con una protección menos.

2. Aquí, renombrarla:

```text
id  username  active  suggestion  movements  taken
3   Bruno     True    bruno       0          False
(1 rows)
```

```bash
python tools/sql.py "UPDATE users SET username = 'bruno' WHERE username = 'Bruno'"
python call.py nobody POST /login username=bruno password=practice-only
```

Hay una fila, el nombre `bruno` está libre, y la contraseña sigue funcionando, porque su hash no depende del nombre. Desactivarla también sería correcto, pero Bruno necesitaría otra cuenta. Una migración para todas es la peor elección: con un `bruno` y un `Bruno`, se detiene en la regla de unicidad, o alguien debe decidir cuál de las dos personas conserva el nombre. Una fila merece una persona que mire. Avisa a Bruno del nombre nuevo y borra `names.sql`.

3. El juez lo encuentra con tu prueba nueva:

```text
caught  a name that can never log in is accepted
        FAILED tests/test_access.py::test_a_name_that_could_never_log_in_is_refused[Bruno]
1 of 1 defects caught.
```

4. Un ejemplo. El número 12 es inventado:

```markdown
# fix: refuse a name that could never log in

Fixes #12.

**What happened.** `python -m app.users add Bruno seller` said "Done.", and Bruno could not log in.

**Cause.** The login accepts only small letters. The command accepted anything. The rule existed in one of the two places.

**Change.** The rule is now `rules.USERNAME`, and both use it. The command says which letters it accepts.

**Proof.** `test_a_name_that_could_never_log_in_is_refused` failed for five names before the change. Suite: 204 passed.

**Before delivering.** People added with a wrong name stay in the database. The query below lists them. Rename each one by hand and tell the person. (The query goes here.)

**Not here.** The login does not turn "Bruno" into "bruno". That would change the contract, and nobody asked for it.
```

Y para Marina: "Bruno ya puede entrar, con `bruno` en minúsculas y la misma contraseña. El comando aceptaba un nombre que el inicio de sesión rechaza; desde ahora avisa al momento, y nadie estaba siendo bloqueado."

Un buen texto se entiende sin abrir el código, tiene una prueba que alguien puede repetir, dice qué no hace el cambio y no olvida las filas viejas. En GitHub, la palabra [Fixes](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue) con el número cierra la issue cuando el pull request entra en la rama predeterminada.

[Volver a la lección](../from-issue-to-fix/README.es.md)

## Documentación para la próxima persona

1. Esa copia tiene las tablas y ninguna fila. El recuento dice 0. El historial de las lámparas está vacío. Y la peligrosa:

```text
product_id  warehouse_id  balance  history
(0 rows)
```

"Ninguna diferencia" también es la respuesta de una base de datos vacía, donde nada puede diferir. Una comprobación que pasa sin nada dentro necesita una segunda que cuente. Por eso la página pide el recuento y dice que se compare con el original.

2. Algunas líneas de una buena tabla de síntomas:

| Lo que ves | Dónde mirar | Causa habitual |
|---|---|---|
| El servicio no inicia | La última línea de su salida | Falta una configuración, y el mensaje dice cuál |
| 503, `database unavailable` | El campo `reason` en el log | La base de datos se detuvo, o la contraseña está mal |
| 503, `database not migrated` | La dirección y después la salida de la migración | La base de datos equivocada, o una migración que falló |
| 500 | La línea `defect` con el mismo número | Un defecto: abre una issue con el número |

Las páginas completas de la guía, en inglés, son el [README](../../../stockhouse/1.0/README.md) y la [página de operación](../../../stockhouse/1.0/docs/operation.md). La segunda está escrita para el ensayo de la tienda, con contenedores. Si ejecutas sin Docker, tus comandos son otros, y está bien: la página describe tu servicio.

3. Un ejemplo inventado de las notas:

| Dónde se detuvo la persona | Qué se corrigió |
|---|---|
| Recibió 401 en `GET /products` y no sabía que hacía falta iniciar sesión | El README ahora lo dice, con el usuario y dónde poner el token |
| Buscó "database" en la página, y solo decía "PostgreSQL" | La tabla usa las palabras que aparecen en la pantalla |

Una buena prueba tiene al menos un lugar donde la persona se detuvo. Si no hubo ninguno, mira si ayudaste. Anota quién lo intentó y cuándo. Si fuiste solo tú, dilo: Q3 pide a alguien que nunca vio el proyecto, y sigue abierto hasta entonces.

[Volver a la lección](../documentation-for-the-next-person/README.es.md)

## La demostración

1. Un ejemplo comentado, acortado:

| Minuto | Marina aprende | Paso |
|---:|---|---|
| 0 | "Sabrás qué puedes vender todavía y por qué el número es ese" | Solo la frase |
| 1 a 3 | El número de cada lugar y la venta que lo cambió | Saldos, venta de 10, historial |
| 4 a 5 | Lo de las 12 lámparas no se repite | 10 apartadas, venta de 6 rechazada con "5 disponibles" |
| 6 | Solo una gerente corrige, con un nombre en el historial | Ana rechazada, Marina aceptada |
| 7 a 8 | Qué pasa cuando se detiene | El fallo planificado y el regreso |
| 9 | Lo que no está: aplicación, gráficos, uso desde otra computadora | Solo palabras, y las preguntas |

Una buena página tiene una idea por línea, un motivo que viene del mensaje de Marina, el fallo con su explicación y los límites antes de las preguntas. La de la guía, en inglés, es [demonstration.md](../../../stockhouse/1.0/docs/demonstration.md).

2. Quedan los saldos, la venta de 6 rechazada, el fallo con el regreso y lo que falta. Los tres primeros responden a la pérdida que inició el proyecto y al miedo de depender de él. El último protege a ambas partes. Las correcciones y el historial pueden salir: ofrécelos en las preguntas.

3. Un ejemplo de cada una:

- "Puede detenerse, como viste. Cuando pasa, avisa y no pierde nada, y ustedes anotan en papel mientras tanto, como acordamos."
- "Hoy no: solo responde en esta máquina, porque la conexión todavía no está cifrada. Eso va antes de que otra computadora lo use."
- "Volvemos a la última copia de los datos, y lo que vino después se escribe otra vez desde el papel. Hoy alguien debe hacer esa copia a mano, y hacerla automática está en la lista de la primera semana."

4. Guarda la salida de un buen ensayo en un archivo. Si el servicio no inicia, date un minuto, avisa y continúa con la salida guardada, diciendo que es del ensayo. Encontrar la causa queda para después, con el número de la petición. El tiempo real casi siempre es mayor que el planificado, y la diferencia te dice qué recortar.

[Volver a la lección](../the-demonstration/README.es.md)

## Revisión con rúbrica

1. Una buena respuesta para cada comentario:

- **Redis: no cambiará.** "Todo el mundo" no es evidencia. Los tokens en PostgreSQL no necesitan otro servidor, y una persona desactivada los pierde en la misma transacción. El motivo está en la decisión sobre los tokens. Una medición que muestre una consulta lenta reabriría el tema.
- **Dos ventas al mismo tiempo: cambió**, pero no las pruebas. El comentario está equivocado, porque `tests/test_simultaneous.py` existe. También es útil, porque una persona honesta no lo encontró. El README ahora tiene una línea que lleva a `docs/testing.md`.
- **El producto no está en el log: las dos son defendibles.** "No cambiará: nadie lo ha necesitado todavía, y el cliente recibe el motivo", o "cambiará, con el `type` del rechazo", que no repite nada que el cliente escribió. Decir "está en la base de datos" es incorrecto: una venta rechazada no deja fila.
- **El puerto: cambió.** La tabla "Si no inicia" ahora tiene el texto del error y la variable `STOCKHOUSE_DB_PORT`. Llevó poco tiempo, y le costó diez minutos a quien revisó.

2. Lo que hay que mirar debe ser una acción, no una opinión. Por ejemplo: "rompe una regla: ¿falla una prueba por ese motivo?", "prueba cada operación sin token", "detén la base de datos y encuentra la causa solo con `operation.md`", "¿falta algo que ninguna página admite?". La tabla completa de la guía, en inglés, está en [review.md](../../../stockhouse/1.0/docs/review.md).

3. Una buena página terminada tiene algo visto en cada línea, al menos un punto por debajo de 2, ninguna respuesta que solo agradece o explica, un commit o una issue para cada cambio, al menos un rechazo con motivo si no estuviste de acuerdo, y el nombre o el papel de quien la rellenó, con la fecha.

[Volver a la lección](../review-with-a-rubric/README.es.md)

## Cerrar la versión 1.0.0

1. Las tres líneas del ejemplo muestran la primera parte. Un ejemplo de lo que cambió del plan:

| Primer plan | Qué pasó | Por qué |
|---|---|---|
| Los productos entran solo con los datos de ejemplo | `POST /products` y `POST /warehouses` | Nadie había preguntado cómo entra el primer producto |
| Retirar del saldo | Retirar de lo disponible | Se estaban vendiendo unidades apartadas |

Y de lo que falta:

| Falta | Quién lo siente | Por qué | Antes de qué |
|---|---|---|---|
| HTTPS | Todos, cuando otra máquina se conecte | El servicio responde solo en esta máquina | Antes de salir de esta máquina |
| Un límite de inicios de sesión equivocados | Quien tiene una contraseña débil, y todos cuando llegan muchos juntos | Nadie de fuera lo alcanza hoy | El mismo momento |
| Una copia de los datos que se ejecuta sola | Marina, el día de un disco roto | Hoy se hace a mano, y la restauración se ensayó | La primera semana de uso real |
| Cambiar una contraseña olvidada | Quien la olvide | La revisión lo encontró | El primer día con personas reales |
| La aplicación y los gráficos | Los vendedores | Una lista responde qué comprar | Después del primer mes, con la lista en uso |

Un buen cierre no tiene requisitos sin línea ni un "sí" sin prueba, tiene al menos un "en parte" o un punto ausente que incomoda y al menos una cosa que harías de otra manera, como escribir la prueba simultánea antes de la primera venta. El de la guía, en inglés, es [closing.md](../../../stockhouse/1.0/docs/closing.md).

2. Un ejemplo, con tu propia fecha:

```markdown
## 1.0.0, 2026-12-28

- The first version that is delivered to Lumen Supplies. From here on, a breaking change goes to a new address, `/v2`.
- Every answer has a number in `X-Request-ID`. Send it when you report a problem.
- **Fixed:** a person added with a capital letter could never log in. The command now refuses the name and says which letters it accepts.
- For whoever runs the service: each request is one line of JSON in the log, and `docs/operation.md` says how to read it.
```

La constante nueva en `rules.py` y las pruebas nuevas quedan fuera: importan a quien cambia el código, y Git cuenta esa historia. En `docs/delivery.md`, volver de la 1.0 a la 0.6 es posible, porque ninguna tabla cambió.

3. En Linux con PostgreSQL 17 en Docker, el juez tardó 80 segundos con cuatro núcleos. El final de cada comando:

```text
1.0.0
204 passed in 15.80s
16 of 16 defects caught.
Milestone 1.0, database running: 0 problem(s).
```

Tus números son mayores si conservaste tus pruebas y tu defecto de M06. La comparación nombra solo lo que cambiaste a propósito, además de las carpetas `__pycache__`. Si el verificador dice que falta `X-Request-ID`, encontró una copia antigua del servicio.

4. Un ejemplo: "Mi proyecto demuestra que puedo llevar un pedido poco claro hasta un servicio entregado. Cualquiera puede comprobarlo: sigue el README, ejecuta `python tools/judge.py` y lee en `docs/closing.md` lo que falta. No demuestra que soporte muchos usuarios ni cómo trabajo en equipo, porque lo probé en una sola máquina y lo escribí sin nadie más."

Una buena respuesta nombra una prueba que una persona desconocida puede ejecutar y un límite. Si tu primera frase pedía más de lo que el proyecto muestra, cambia la frase y conserva el proyecto. Aquí termina el camino del pedido a la entrega. Lo que viene después, otro cliente u otra versión, empieza de nuevo con un mensaje poco claro.

[Volver a la lección](../closing-version-one/README.es.md)
