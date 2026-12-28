# Contratos preliminares

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Versión 0.1.0. Ninguna integración está activa.

## Manifiesto del currículo

El [manifiesto](../../../../curriculum/manifest.json) es el inventario planificado, verificado con su [esquema](../../../../schemas/curriculum-manifest.schema.json).

- Los ID de las entradas siguen `mNN.semantic-slug` y no cambian con los títulos ni las traducciones.
- El orden es el de navegación. Los prerrequisitos solo apuntan a módulos y entradas anteriores, así que los ciclos son imposibles.
- Los títulos y objetivos existen en `en`, `pt-BR` y `es`, con el mismo número de objetivos.
- Una ruta planificada todavía no puede existir. Una entrada publicada necesita sus tres archivos, y una lección publicada también necesita la estructura fija de secciones.

## Referencia

Doce categorías, con 100 registros en total. Cada registro tiene un título único en toda la referencia, su finalidad, un bloque de sintaxis, un bloque de ejemplo, un cuidado, la lección que enseña el tema y una página oficial. Los títulos y el código son iguales en los tres idiomas. `tests/test_reference.py` lo comprueba.

## Stockhouse

[Stockhouse](../../../../stockhouse/0.1/app/main.py) 0.1 lee `STOCKHOUSE_DATABASE_URL`, que debe empezar con `postgresql+psycopg://`; sin ella el servicio no inicia, y el error nunca muestra el valor. `GET /health` devuelve 200 y la versión mientras el proceso está vivo. `GET /ready` devuelve 200 cuando PostgreSQL responde y 503 cuando no responde, y se recupera sin reiniciar. La versión tiene una sola fuente, `app/__init__.py`, y empieza con el nombre de la carpeta del hito. Los hitos siguientes amplían este contrato.

[Stockhouse 0.2](../../../../stockhouse/0.2/app/main.py) mantiene las mismas operaciones. `GET /ready` ahora también pide cada tabla y columna que la versión usa: responde 503 con `database not migrated` cuando falta alguna y con `database unavailable` cuando PostgreSQL no responde. Las migraciones se ejecutan en un paso separado, `python -m alembic upgrade head`, y `python -m app.seed` carga los datos de ejemplo y puede ejecutarse de nuevo. Estar listo no demuestra que la versión pueda escribir.

[Stockhouse 0.3](../../../../stockhouse/0.3/docs/api.md) añade las operaciones de las existencias. Todo cambio de un saldo bloquea su fila, pregunta a las reglas y escribe su movimiento en la misma transacción. Todo rechazo es `application/problem+json`. La cabecera opcional `Idempotency-Key` hace seguro repetir un movimiento, una transferencia o una reserva.

[Stockhouse 0.4](../../../../stockhouse/0.4/docs/roles.md) pide un token en toda operación, salvo en `GET /health`, `GET /ready` y `POST /login`. Solo un gerente corrige las existencias y registra productos o almacenes. Las personas de ejemplo tienen una contraseña pública y existen solo para la práctica. Los [riesgos abiertos](../../../../stockhouse/0.4/docs/security.md) forman parte del contrato: esta versión no está lista para una red.

[Stockhouse 0.5](../../../../stockhouse/0.5/docs/testing.md) tiene el mismo comportamiento. `contract.json` es la promesa de la API, y `tools/contract.py` encuentra lo que rompería a un cliente. `tools/judge.py` planta los defectos de `tools/defects.json` en copias, y la suite debe detectar cada uno.

[Stockhouse 0.6](../../../../stockhouse/0.6/docs/delivery.md) tiene la misma API. `compose.yaml` inicia todo desde una copia limpia, y `compose.shop.yaml` ejecuta una imagen que ya existe con reglas estrictas, que son las predeterminadas: la contraseña pública solo funciona con `STOCKHOUSE_ENVIRONMENT=practice`. La dirección puede venir del archivo indicado en `STOCKHOUSE_DATABASE_URL_FILE`. `tools/version.py` rechaza una versión, un changelog, un contrato y una etiqueta que no coinciden. Los workflows son para el repositorio del estudiante y nunca se ejecutan en este.

[Stockhouse 1.0](../../../../stockhouse/1.0/docs/operation.md) añade una línea de JSON por petición y la cabecera `X-Request-ID`, siempre elegida por el servicio. Un error inesperado responde 500 con el mismo número. Lo que falta está en la [página de cierre](../../../../stockhouse/1.0/docs/closing.md): esta versión no está lista para una red.

## Práctica

[`practice/check.py`](../../../../practice/check.py) comprueba un servicio en ejecución desde fuera, como hace un cliente. Recibe el hito, la dirección y el estado de la base de datos, envía peticiones solo al propio equipo del estudiante, muestra cada problema y termina con 1 cuando hay alguno. Nunca lee ni ejecuta el código del estudiante. [`practice/defects/`](../../../../practice/defects/0.1.json) tiene un archivo por hito, con defectos plantados y los problemas exactos que cada uno debe causar. `scripts/project_smoke.py` demuestra ambos en CI. Un hito nuevo trae su comprobación y sus defectos.

## Proyectos y evaluaciones

[`practice/exercise.py`](../../../../practice/exercise.py) inicia un proyecto o un desafío en una carpeta nueva y lo comprueba. Copia el trabajo, ejecuta las pruebas fijas del ejercicio en un esquema propio, y nunca cambia la carpeta del estudiante. Cuando el ejercicio pide pruebas, también planta defectos y espera que las pruebas del estudiante los detecten. Ejecuta el código de esa carpeta, así que úsalo solo con tu propio trabajo.

Cada `exercise.json` indica el hito, los problemas del inicio y los defectos plantados, con las pruebas que deben fallar. [`scripts/practice_contract.py`](../../../../scripts/practice_contract.py) demuestra todo eso. Los archivos equivocados a propósito lo dicen en sus primeras líneas. [`scripts/projects.py`](../../../../scripts/projects.py) compara las páginas de los proyectos con los archivos.

Los archivos de [`assessments`](../../../../assessments/quizzes.json) son la fuente de `quizzes`, `challenges` e `interviews`. Nadie edita esas páginas a mano: `python -m scripts.assessments --write` las crea, y CI rechaza una página diferente. Cada registro tiene un ID que no cambia y al menos una lección.

## Learning Hub

Un sitio usa un único commit aprobado, con un lock que guarda él mismo. El [contrato](../../../../integration/contract.json) lista los archivos de datos y las rutas congeladas, la [página de entrega](../../../learning-hub/handoff.es.md) tiene las reglas, y el [consumidor de referencia](../../../../scripts/consumer.py) las aplica. La CI comprueba que rechaza cada caso inválido.
