# Comandos de contenedor y pipeline

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

De una copia limpia a una imagen, un pipeline y una versión. Los comandos de Docker necesitan Docker con Compose.

## docker compose up --build --detach --wait

Construye la imagen, crea las tablas y termina cuando la API está lista.

**Sintaxis**

```bash
docker compose up --build --detach --wait
```

**Ejemplo**

```text
(the last lines, shortened)
 Container stockhouse-migrate-1 Exited
 Container stockhouse-database-1 Healthy
 Container stockhouse-api-1 Healthy
```

**Cuidado:** Sin `--build`, Compose usa la imagen que ya existe, y tu último cambio no está en ella.

**Aprende:** [Todo con un comando](../../modules/m07/everything-with-one-command/README.es.md) · [Documentación](https://docs.docker.com/reference/cli/docker/compose/up/)

## docker compose down

Detiene y elimina los contenedores y la red. Los datos quedan en su volumen.

**Sintaxis**

```bash
docker compose down
```

**Ejemplo**

```bash
docker compose down             # the data stays
docker compose down --volumes   # the practice data is deleted too
```

**Cuidado:** Nada recupera lo que borra `--volumes`. Nunca lo uses en la tienda.

**Aprende:** [Todo con un comando](../../modules/m07/everything-with-one-command/README.es.md) · [Documentación](https://docs.docker.com/reference/cli/docker/compose/down/)

## service_completed_successfully

Hace que la API espere a que la migración termine sin error. Si la migración falla, la nueva versión no empieza.

**Sintaxis**

```yaml
depends_on:
  SERVICE:
    condition: service_completed_successfully
```

**Ejemplo**

```yaml
# compose.yaml, shortened
migrate:
  command: ["python", "-m", "alembic", "upgrade", "head"]
  depends_on:
    database:
      condition: service_healthy
api:
  depends_on:
    migrate:
      condition: service_completed_successfully
```

**Cuidado:** La forma corta de `depends_on` espera solo el inicio. Una base de datos que inició todavía puede rechazar conexiones.

**Aprende:** [Cuándo migrar](../../modules/m07/when-to-migrate/README.es.md) · [Documentación](https://docs.docker.com/compose/how-tos/startup-order/)

## USER

Ejecuta el servicio sin root, para que un defecto del servicio tenga menos poder dentro del contenedor.

**Sintaxis**

```text
USER UID:GID
```

**Ejemplo**

```text
Dockerfile:  USER 10001:10001

docker compose exec api id -u
10001
```

**Cuidado:** Lo que va antes de `USER` todavía se ejecuta como root, así que ponlo después de instalar los paquetes. Usa un número, que cualquiera puede comprobar.

**Aprende:** [Una imagen para Stockhouse](../../modules/m07/an-image-for-stockhouse/README.es.md) · [Documentación](https://docs.docker.com/reference/dockerfile/#user)

## .dockerignore

Decide qué puede llegar a la construcción de la imagen. Este deja todo fuera y permite solo lo que la imagen necesita.

**Sintaxis**

```text
*
!WHAT THE IMAGE NEEDS
```

**Ejemplo**

```text
*
!alembic.ini
!app
!migrations
!requirements/runtime.txt
**/__pycache__
```

**Cuidado:** Una lista de lo que se excluye olvida el próximo archivo secreto. Con una lista de lo que se permite, un archivo nuevo queda fuera por defecto.

**Aprende:** [Una imagen para Stockhouse](../../modules/m07/an-image-for-stockhouse/README.es.md) · [Documentación](https://docs.docker.com/build/concepts/context/#dockerignore-files)

## pip install --require-hashes

Instala exactamente los paquetes fijados y se detiene si un archivo es diferente.

**Sintaxis**

```bash
python -m pip install --require-hashes --only-binary :all: -r FILE
```

**Ejemplo**

```bash
python -m pip install --require-hashes --only-binary :all: -r requirements/dev.txt
```

**Cuidado:** Cada paquete necesita una versión y un hash, también los que trae otro paquete. No edites `requirements/dev.txt` a mano: cambia `requirements/dev.in` y fija las versiones de nuevo.

**Aprende:** [Preparar el entorno](../../modules/m00/preparing-the-environment/README.es.md) · [Documentación](https://pip.pypa.io/en/stable/topics/secure-installs/)

## needs

Ordena los jobs del pipeline. La imagen se construye solo cuando las pruebas y las migraciones pasaron.

**Sintaxis**

```yaml
jobs:
  JOB:
    needs: OTHER JOB
```

**Ejemplo**

```yaml
# .github/workflows/pipeline.yml, shortened
jobs:
  tests:
    name: Tests and migrations
  image:
    name: Image from a clean copy
    needs: tests
```

**Cuidado:** Cuando el primer job falla, el segundo se omite y no prueba nada. Lee el primer fallo, no la última línea.

**Aprende:** [El pipeline del proyecto](../../modules/m07/the-project-pipeline/README.es.md) · [Documentación](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idneeds)

## git tag

Da a un commit el nombre de una versión. En Stockhouse, enviar la etiqueta inicia el workflow que publica la imagen.

**Sintaxis**

```bash
python tools/version.py vX.Y.Z
git tag vX.Y.Z
git push origin vX.Y.Z
```

**Ejemplo**

```text
python tools/version.py v1.0.0
1.0.0

python tools/version.py v1.0.1
app/__init__.py says 1.0.0, and the tag says 1.0.1
```

**Cuidado:** Comprueba antes de crear la etiqueta y nunca muevas una etiqueta ya enviada. Una corrección es un número nuevo.

**Aprende:** [Del commit a la versión](../../modules/m07/from-commit-to-version/README.es.md) · [Documentación](https://git-scm.com/docs/git-tag)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Patrones de prueba](../testing-patterns/README.es.md) · [Siguiente: Logs y diagnóstico](../logs-and-diagnosis/README.es.md)
