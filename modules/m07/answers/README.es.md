# M07: Respuestas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Una imagen para Stockhouse

1. Con `.dockerignore`, aparecen los mismos cuatro nombres: la lista sigue decidiendo, y `COPY . .` solo puede copiar lo que pasó. Sin él, entra todo:

```text
.env
.git
.gitignore
.venv
Dockerfile
alembic.ini
app
call.py
...
```

`docker run --rm stockhouse:lab cat .env` imprime la contraseña inventada. Aquí la imagen también creció de 261 a 350 MB. Las dos protecciones son independientes: nombrar cada carpeta en `COPY` protege mientras nadie cambie el `Dockerfile`, y `.dockerignore` protege cuando alguien lo cambia.

2. Una capa solo se reutiliza mientras todo lo anterior es igual. En el orden cambiado, el comentario va antes que los paquetes, así que se instalan otra vez: 10 s aquí. En el orden original, solo se ejecuta de nuevo `COPY app app`, y la construcción tardó 1 s. Los tiempos varían, y la diferencia se paga en cada cambio pequeño.

3. Ganas correcciones sin trabajo, el día de alguna construcción. Pierdes la respuesta a "¿qué cambió?": el mismo commit da imágenes distintas, y un problema nuevo puede llegar sin una línea en el historial. Con el digest, la corrección es un commit, con sus pruebas. El precio es que alguien debe acordarse, así que escribe en tu plan quién mira y con qué frecuencia.

[Volver a la lección](../an-image-for-stockhouse/README.es.md)

## Todo con un comando

1. Los dos se rechazan:

```text
touch: cannot touch '/srv/stockhouse/x': Read-only file system
touch: cannot touch '/tmp/x': Read-only file system
```

El primero se rechazaría también sin `read_only`, porque el usuario 10001 no es dueño de la carpeta. Si el servicio necesitara un archivo, abre un lugar para él: `tmpfs` para algo temporal o un volumen para algo que debe quedarse. No quites la protección de todo lo demás.

2. `migrate` falla, y `api` nunca inicia:

```text
connection to server at "127.0.0.1", port 5432 failed: Connection refused

stockhouse-clean-api-1        Created
stockhouse-clean-database-1   Up 4 seconds (healthy)
stockhouse-clean-migrate-1    Exited (1) Less than a second ago
```

Dentro de un contenedor, `127.0.0.1` es el propio contenedor. Al otro servicio se llega por su nombre. El estado ya dice dónde mirar: el primero que no terminó bien, con `docker compose logs migrate`.

3. Funcionó seis veces de seis aquí, así que probablemente no viste diferencia. No lo aceptes. `service_started` solo dice que el proceso empezó. PostgreSQL estuvo listo antes de que Alembic preguntara, por suerte de los tiempos de esta máquina. En un disco más lento el orden puede ser el otro, y el fallo aparecería el primer día de otra persona. Es la misma trampa de los hilos de M06: un resultado que depende de quién es más rápido.

[Volver a la lección](../everything-with-one-command/README.es.md)

## Configuración por entorno

1. Ejecutado en Linux:

```text
1 starts: Settings(practice=True)
2 stops: The password in STOCKHOUSE_DATABASE_URL is public. Choose another one, or set STOCKHOUSE_ENVIRONMENT=practice on your own machine
3 starts: Settings(practice=False)
4 stops: STOCKHOUSE_ENVIRONMENT must be practice or shop
5 stops: Set STOCKHOUSE_DATABASE_URL or STOCKHOUSE_DATABASE_URL_FILE, and not both
6 starts: Settings(practice=False)
```

En la línea 5, el servicio podría elegir una de las dos. Se niega, porque quien definió las dos tiene una idea equivocada de cuál se usa.

2. El último: `123456` pasa. La comprobación solo conoce una contraseña mala, la pública, y no dice nada de las otras. Una lista de contraseñas malas nunca terminaría. La mejor respuesta es que ninguna persona la elija: `new_secrets.py` crea una aleatoria. Escribe ese límite en las consecuencias de la decisión.

3. La base de datos guarda la contraseña de su primer inicio, en su volumen. El archivo nuevo deja fuera al servicio, y `migrate` falla:

```text
FATAL:  password authentication failed for user "stockhouse"
```

Por eso la herramienta se niega, y por eso la carpeta necesita una copia segura. Para cambiar la contraseña de verdad, cámbiala primero en PostgreSQL, con `ALTER ROLE`, y después en los archivos.

4. Una buena página tiene las tres opciones (dos imágenes, una configuración que protege, una configuración que abre), dice qué pasa en cada una cuando alguien olvida y admite que la comprobación solo conoce una contraseña.

[Volver a la lección](../configuration-per-environment/README.es.md)

## Cuándo migrar

1. Con el bloqueo, las siete pruebas pasan en 2 s aquí. Sin él, una falla después de los 20 segundos que espera:

```text
E       AssertionError: nobody waited for the lock
FAILED tests/test_migrations.py::test_two_versions_that_start_together_migrate_one_at_a_time
1 failed, 6 passed in 21.27s
```

La prueba hace el papel de la primera copia: retiene el bloqueo y espera hasta que PostgreSQL dice que la migración está bloqueada. Es la técnica de [Probar peticiones simultáneas](../../m06/testing-simultaneous-requests/README.es.md), así que falla siempre, y no una vez de cada tres.

2. La migración falla igual en las dos, porque `Cable, 10 metres` tiene 16 caracteres:

```text
psycopg.errors.CheckViolation: check constraint "products_short_name" of relation "products" is violated by some row
```

| Forma | `migrate` | `/ready` después |
|---|---|---|
| A | Falló | 200: la versión antigua nunca se detuvo |
| B | Falló | Sin respuesta: el contenedor antiguo ya había sido reemplazado, y el nuevo no inició |

En la forma B nadie vende hasta que alguien actúe. La base de datos está a salvo en las dos: la migración se ejecutó en una transacción, y la versión sigue siendo 0004.

3. Un ejemplo, acortado: "La migración es un paso de la entrega, con la misma imagen. Rechazamos a la persona, que olvida, y el inicio del servicio, porque cada copia lo intenta. En la práctica, basta un comando. En la tienda, ejecutamos primero `migrate` y después `up`, para que una migración rechazada no detenga las ventas. Para eso, la versión antigua debe funcionar con las tablas nuevas, así que cada migración solo añade, y lo que se elimina espera a una versión posterior."

Una buena página dice quién la ejecuta, qué pasa cuando falla, la condición que enseñó M03 sobre dos versiones vecinas y qué no protege el bloqueo.

[Volver a la lección](../when-to-migrate/README.es.md)

## El pipeline del proyecto

1. El paso 2, `alembic check`. La copia limpia tiene el modelo, pero no la migración:

```text
FAILED: New upgrade operations detected: [('add_column', None, 'products', Column('unit', String(length=20), table=<products>))]
```

Dos pruebas también fallarían, pero el primer paso en rojo ya dice qué falta. Ningún comando en la máquina de esa persona podía verlo, porque el archivo estaba allí.

2. Solo el paso 4. Todas las pruebas pasan, porque `httpx2` está en `dev.txt`. La imagen instala `runtime.txt`, y `api` se detiene:

```text
ModuleNotFoundError: No module named 'httpx2'
```

3. El último comando, que imprime 0 en lugar de 10001. El servicio inicia y responde 200, así que sin esta comprobación nadie lo notaría.

4. Ninguno. La suite pasó de 14 a 20 s aquí, y un pipeline en verde no lo muestra. Nadie pidió un número de segundos en los requisitos, así que nada lo comprueba. Si Marina pide uno, se convierte en un requisito y después en un paso. No añadas un límite de tiempo solo porque es posible: en una máquina compartida fallaría por suerte.

5. Aquí el juez tardó 50 s, contra 15 s de la suite. El hito lo ejecuta cuando cambia la suite y antes de una entrega. Juzga las pruebas, no el cambio, así que un cambio normal no aprende nada de él. "En cada cambio" también es defendible mientras un minuto no moleste a nadie. "Nunca" no lo es: un juez que nadie ejecuta es solo un archivo.

[Volver a la lección](../the-project-pipeline/README.es.md)

## Del commit a la versión

1. El paso "The version is the same everywhere" volvió a `pipeline.yml`. `python -m pytest -q` pasa, con siete pruebas más, las de `test_version.py`.

2. Solo el primero pasa. En el mismo orden:

```text
0.6.0
app/__init__.py says 0.6.0, and the tag says 0.6.0, without the v
app/__init__.py says 0.6.0, and the tag says 0.6
app/__init__.py says 0.6.0, and the tag says 0.5.0
```

`release.yml` inicia con etiquetas como `v0.6`, y este paso lo detiene antes de que exista ninguna imagen. El nombre `0.6.0` ni siquiera lo inicia, porque el workflow espera una `v`.

3. Los tres primeros entran, porque alguien los usará o se los encontrará. El bloqueo entra como resultado, y no como técnica: "Varias copias pueden iniciar las migraciones juntas: se ejecutan una a la vez". El pipeline y el nombre de una prueba quedan fuera: nadie fuera del equipo los ve, y el historial de Git los tiene. La entrada completa de la guía está en [CHANGELOG.md](../../../stockhouse/0.6/CHANGELOG.md).

Una buena entrada empieza por lo que obliga a alguien a actuar, no usa el nombre de una función y dice "ninguna operación de la API cambió" cuando es verdad.

4. "Nadie la vio" no se puede comprobar. Quien ya tiene la imagen se queda con la antigua, con el mismo nombre, y entonces dos cosas distintas responden `0.6.0` en `/health`. Entrega la 0.6.1, con una línea que dice qué estaba mal. El error queda visible una hora, y la confusión duraría mucho más.

[Volver a la lección](../from-commit-to-version/README.es.md)

## Volver a una versión anterior

1. No. El paso `migrate` de la imagen antigua no conoce el número que tiene la base de datos, y `api` espera que termine bien:

```text
FAILED: Can't locate revision identified by '0005'
service "migrate" didn't complete successfully: exit 255
```

Es un buen descubrimiento para un día tranquilo. La vuelta del ejemplo funcionó con el comando de siempre solo porque 0.5 y 0.6 tienen las mismas migraciones.

2. El servicio inicia, y `/ready` dice `ready`: todas las columnas están ahí. La lista de productos funciona. La reserva no:

```text
{"status":"ready"}
500 {"type":"/problems/internal","title":"The service failed","status":500,"detail":"The failure was recorded. Trying again may not help."}
```

La versión 0.6 promete tres estados en su contrato, y FastAPI se niega a enviar un cuarto. Ninguna tabla está mal. Una **fila** cerró la vuelta, y solo para las peticiones que la tocan.

3. PostgreSQL lo rechaza, y la base de datos sigue en 0005:

```text
psycopg.errors.CheckViolation: check constraint "reservations_known_state" of relation "reservations" is violated by some row
```

Alguien debe traducir primero las filas, y entonces el camino se abre:

```bash
python tools/sql.py "UPDATE reservations SET state = 'released' WHERE state = 'expired'"
python -m alembic downgrade 0004
```

Las unidades quedan bien en los dos casos, porque ninguno de los dos estados aparta nada. Lo que se pierde, para siempre, es la diferencia entre "alguien la liberó" y "nadie vino". Esa es una pregunta para Marina, no solo para ti. Compara con la transferencia de M06: allí no existía una traducción honesta.

4. Si el defecto de 0.7 detiene las ventas, vuelve solo en el código, con `--no-deps`: las ventas vuelven, y algunas reservas responden 500 hasta la corrección. Si el defecto es pequeño, sigue adelante con 0.7.1. Volver en la base de datos es la última opción. Para mantener el camino abierto, usa dos entregas, como hizo M03 con una columna: 0.7 aprende a **leer** `expired` y nadie lo escribe todavía; 0.8 empieza a escribirlo. Entonces 0.8 puede volver a 0.7.

5. Un ejemplo:

| De | A | ¿Es posible? |
|---|---|---|
| 0.6 | 0.5 | Sí, con el comando de siempre: mismas migraciones. La contraseña pública se acepta otra vez |
| 0.6 | 0.3 | Iniciaría, sin ningún login. No lo hagas |
| Una versión con una migración nueva | La anterior | Solo si lee las filas nuevas, y con `--no-deps api` |

Una buena sección nombra el comando, dice qué se pierde en cada línea y tiene una línea que dice que no.

[Volver a la lección](../going-back/README.es.md)

## Prueba en una máquina limpia

1. y 3. Un README que pasa, para el camino con Docker. Es corto, y cada comando tiene lo que aparece después:

```markdown
# Stockhouse

The stock of a company with more than one warehouse. Lumen Supplies and its people are invented.

## Start it

You need Docker with Compose.

    docker compose up --build --detach --wait
    docker compose run --rm api python -m app.seed

The second command says `7 movements added.` Open http://127.0.0.1:8000/docs. In `POST /login`, send the
user `marina` with the password `practice-only`, which is public and only for practice. Copy the `token` to
the button Authorize, and try `GET /products`: it answers three products, with 25 lamps.

## Run the tests

You need Python 3.12 or later. In a new environment, install `requirements/dev.txt` with `--require-hashes`.
Set `STOCKHOUSE_ENVIRONMENT` to `practice` and `STOCKHOUSE_DATABASE_URL` to
`postgresql+psycopg://stockhouse:practice-only@127.0.0.1:5433/stockhouse`. Then: `python -m pytest`

## Stop it

`docker compose down` keeps the data. With `--volumes`, it deletes the practice database.
```

Estas son las paradas encontradas aquí con la primera versión, y las que vienen después si ejecutas las pruebas:

| Paso | Qué pasó | Qué faltaba |
|---|---|---|
| Entrar | 401 | Los datos de ejemplo |
| `python -m pytest` | `STOCKHOUSE_DATABASE_URL must be set`, en más de cien pruebas | La dirección |
| Lo mismo, con la dirección | `The password in STOCKHOUSE_DATABASE_URL is public` | `STOCKHOUSE_ENVIRONMENT` |

Sin Docker, "Start it" tiene más pasos: crear el usuario y la base de datos, crear el entorno, instalar, definir las dos variables, `python -m alembic upgrade head`, `python -m app.seed` y `python -m uvicorn app.main:create_app --factory`. El paso más fácil de olvidar es la migración, y `/ready` responde `database not migrated`.

Tu lista es buena si tiene al menos una parada que te sorprendió, si cada parada se convirtió en una línea del README y no en un arreglo en el clon, y si la última ronda no tuvo ninguna. Una lista vacía en la primera ronda suele significar que ayudaste con lo que sabes.

4. y 5. Aquí, en Linux con PostgreSQL 17 en Docker, con cuatro núcleos y un juez de 75 s:

```text
Milestone 0.6, database running: 0 problem(s).
189 passed in 15.43s
14 of 14 defects caught.
0.6.0
```

Tus números de pruebas y de defectos son un poco mayores si conservaste lo que añadiste. La comparación de `app` solo nombra `settings.py`, con el `.strip()` de M00, además de las carpetas `__pycache__`. M08 vuelve a este README para quien va a cuidar el servicio, y no solo iniciarlo.

[Volver a la lección](../a-clean-machine/README.es.md)
