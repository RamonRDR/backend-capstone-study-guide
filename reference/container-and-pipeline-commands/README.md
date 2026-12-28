# Container and Pipeline Commands

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

From a clean copy to an image, a pipeline and a version. The Docker commands need Docker with Compose.

## docker compose up --build --detach --wait

Builds the image, creates the tables and returns when the API is ready.

**Syntax**

```bash
docker compose up --build --detach --wait
```

**Example**

```text
(the last lines, shortened)
 Container stockhouse-migrate-1 Exited
 Container stockhouse-database-1 Healthy
 Container stockhouse-api-1 Healthy
```

**Caution:** Without `--build`, Compose uses the image that exists, and your last change is not in it.

**Learn:** [Everything with One Command](../../modules/m07/everything-with-one-command/README.md) · [Documentation](https://docs.docker.com/reference/cli/docker/compose/up/)

## docker compose down

Stops and removes the containers and the network. The data stays in its volume.

**Syntax**

```bash
docker compose down
```

**Example**

```bash
docker compose down             # the data stays
docker compose down --volumes   # the practice data is deleted too
```

**Caution:** Nothing brings back what `--volumes` deletes. Never use it in the shop.

**Learn:** [Everything with One Command](../../modules/m07/everything-with-one-command/README.md) · [Documentation](https://docs.docker.com/reference/cli/docker/compose/down/)

## service_completed_successfully

Makes the API wait until the migration ends without an error. If the migration fails, the new version does not start.

**Syntax**

```yaml
depends_on:
  SERVICE:
    condition: service_completed_successfully
```

**Example**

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

**Caution:** The short form of `depends_on` waits only for the start. A database that started may still refuse connections.

**Learn:** [When to Migrate](../../modules/m07/when-to-migrate/README.md) · [Documentation](https://docs.docker.com/compose/how-tos/startup-order/)

## USER

Runs the service without root, so that a defect of the service has less power inside the container.

**Syntax**

```text
USER UID:GID
```

**Example**

```text
Dockerfile:  USER 10001:10001

docker compose exec api id -u
10001
```

**Caution:** What comes before `USER` still runs as root, so put it after the installation of the packages. Use a number, which anyone can check.

**Learn:** [An Image for Stockhouse](../../modules/m07/an-image-for-stockhouse/README.md) · [Documentation](https://docs.docker.com/reference/dockerfile/#user)

## .dockerignore

Decides what can reach the build. This one keeps everything out and lets in only what the image needs.

**Syntax**

```text
*
!WHAT THE IMAGE NEEDS
```

**Example**

```text
*
!alembic.ini
!app
!migrations
!requirements/runtime.txt
**/__pycache__
```

**Caution:** A list of what to exclude forgets the next secret file. With a list of what to allow, a new file stays out by default.

**Learn:** [An Image for Stockhouse](../../modules/m07/an-image-for-stockhouse/README.md) · [Documentation](https://docs.docker.com/build/concepts/context/#dockerignore-files)

## pip install --require-hashes

Installs exactly the packages that were locked, and stops if a file is different.

**Syntax**

```bash
python -m pip install --require-hashes --only-binary :all: -r FILE
```

**Example**

```bash
python -m pip install --require-hashes --only-binary :all: -r requirements/dev.txt
```

**Caution:** Every package needs a version and a hash, also the ones that another package brings. Do not edit `requirements/dev.txt` by hand: change `requirements/dev.in` and lock again.

**Learn:** [Preparing the Environment](../../modules/m00/preparing-the-environment/README.md) · [Documentation](https://pip.pypa.io/en/stable/topics/secure-installs/)

## needs

Orders the jobs of the pipeline. The image is built only when the tests and the migrations passed.

**Syntax**

```yaml
jobs:
  JOB:
    needs: OTHER JOB
```

**Example**

```yaml
# .github/workflows/pipeline.yml, shortened
jobs:
  tests:
    name: Tests and migrations
  image:
    name: Image from a clean copy
    needs: tests
```

**Caution:** When the first job fails, the second one is skipped and proves nothing. Read the first failure, not the last line.

**Learn:** [The Project Pipeline](../../modules/m07/the-project-pipeline/README.md) · [Documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idneeds)

## git tag

Gives a commit the name of a version. In Stockhouse, sending the tag starts the workflow that publishes the image.

**Syntax**

```bash
python tools/version.py vX.Y.Z
git tag vX.Y.Z
git push origin vX.Y.Z
```

**Example**

```text
python tools/version.py v1.0.0
1.0.0

python tools/version.py v1.0.1
app/__init__.py says 1.0.0, and the tag says 1.0.1
```

**Caution:** Check before you create the tag, and never move a tag that was sent. A correction is a new number.

**Learn:** [From Commit to Version](../../modules/m07/from-commit-to-version/README.md) · [Documentation](https://git-scm.com/docs/git-tag)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Testing Patterns](../testing-patterns/README.md) · [Next: Logs and Diagnosis](../logs-and-diagnosis/README.md)
