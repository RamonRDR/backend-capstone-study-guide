# Preparar el entorno

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Instalar los paquetes bloqueados e iniciar PostgreSQL con Docker o sin él

## Prerrequisitos

[El proyecto Stockhouse](../the-stockhouse-project/README.es.md), [Python 3.12](https://www.python.org/downloads/) o posterior, y [Docker](https://docs.docker.com/get-started/get-docker/) o [PostgreSQL 17](https://www.postgresql.org/download/). Solo necesitas uno de los dos últimos.

## Conceptos

El servicio tiene tres partes que preparar: los paquetes, un servidor de base de datos y la dirección que los une.

- **Paquetes:** `requirements/dev.in` tiene los pocos que elegimos. `requirements/dev.txt` se genera a partir de él y bloquea cada paquete con su versión exacta y un hash de su contenido. Con `--require-hashes`, pip rechaza un archivo distinto del que probamos.
- **Servidor:** PostgreSQL es un programa que sigue en ejecución y espera conexiones. Esto es distinto de SQLite, que es solo un archivo. Un servidor puede estar detenido, ocupado o fuera de alcance, y tu servicio debe convivir con eso.
- **Dirección:** usuario, contraseña, máquina, puerto y nombre de la base de datos, en una variable de entorno. El código es el mismo en cada máquina, y solo cambia la dirección.

## Ejemplos

Primero, trae la lista de paquetes y el archivo de la base de datos a tu carpeta y entra en ella. Estos comandos funcionan en Bash y en PowerShell. Si `python` no existe en tu equipo Linux o macOS, usa `python3` para crear el entorno:

```bash
cp -r backend-capstone-study-guide/stockhouse/requirements my-stockhouse/
cp backend-capstone-study-guide/stockhouse/compose.yaml my-stockhouse/
cd my-stockhouse
python -m venv .venv
```

Activa el entorno. En Bash:

```bash
source .venv/bin/activate
```

En PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Instala los paquetes:

```bash
python -m pip install --require-hashes -r requirements/dev.txt
```

Con Docker, un comando inicia PostgreSQL y espera hasta que responda:

```bash
docker compose up --detach --wait
docker compose ps
```

Sin Docker, abre `psql` como administrador de tu PostgreSQL y crea el mismo usuario y la misma base de datos. En Linux el comando suele ser `sudo -u postgres psql`. En Windows, abre "SQL Shell (psql)" desde el menú Inicio:

```sql
CREATE ROLE stockhouse LOGIN PASSWORD 'practice-only';
CREATE DATABASE stockhouse OWNER stockhouse;
```

Después define la dirección. Aquí Docker usa el puerto 5433, para no chocar con un PostgreSQL que ya tengas. En Bash:

```bash
export STOCKHOUSE_DATABASE_URL="postgresql+psycopg://stockhouse:practice-only@127.0.0.1:5433/stockhouse"
```

En PowerShell:

```powershell
$env:STOCKHOUSE_DATABASE_URL = "postgresql+psycopg://stockhouse:practice-only@127.0.0.1:5433/stockhouse"
```

Sin Docker, escribe 5432 en lugar de 5433. Ese es el puerto habitual de un PostgreSQL instalado.

## Resultados esperados

Las pruebas del hito usan las tres partes juntas, así que son la mejor comprobación del entorno:

```bash
python -m pytest -q
```

El tiempo cambia en cada ejecución:

```text
.........                                                                [100%]
9 passed in 0.20s
```

Esto se ejecutó en Linux con PostgreSQL 17 en Docker. El proyecto ejecuta las mismas pruebas en Windows, con PostgreSQL instalado directamente, en cada cambio.

## Errores comunes

"STOCKHOUSE_DATABASE_URL must be set": la variable solo existe en la terminal donde la escribiste, así que defínela de nuevo en cada terminal nueva. "No module named pytest": el entorno no está activo. PowerShell se niega a ejecutar `Activate.ps1`: permítelo solo en esta ventana con `Set-ExecutionPolicy -Scope Process RemoteSigned`. "Port is already allocated": otra cosa usa el 5433. Define `STOCKHOUSE_DB_PORT` con otro número antes de `docker compose up` y usa el mismo número en la dirección.

## Seguridad

La contraseña `practice-only` es pública. Es aceptable porque el contenedor solo escucha en `127.0.0.1` y guarda datos inventados. No la uses nunca para otra cosa. `docker compose stop` conserva los datos. `docker compose down --volumes` borra la base de datos de práctica de Stockhouse, con todo lo que contiene.

## Actividad guiada

Con las nueve pruebas pasando, rompe una parte cada vez. Antes de cada ejecución, escribe lo que esperas: cuántas pruebas fallan y qué mensaje verás. Después devuelve todo a la normalidad.

1. Cambia el puerto de la dirección a 1, donde nada escucha, y ejecuta las pruebas.
2. Elimina la variable y ejecuta las pruebas. En Bash, usa `unset STOCKHOUSE_DATABASE_URL`. En PowerShell, usa `Remove-Item Env:STOCKHOUSE_DATABASE_URL`.

¿Cuál de las dos situaciones es más fácil de entender por el mensaje, y por qué? Compara con la [respuesta](../answers/README.es.md#preparar-el-entorno).

## Resumen

Paquetes bloqueados, un PostgreSQL en ejecución y una dirección son todo lo que Stockhouse necesita. Las pruebas usan los tres juntos, así que empieza por ellas cuando algo parezca mal.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: El proyecto Stockhouse](../the-stockhouse-project/README.es.md) · [Siguiente: Ejecutar el primer hito](../running-the-first-milestone/README.es.md)
