# Comandos de container e pipeline

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

De uma cópia limpa a uma imagem, um pipeline e uma versão. Os comandos do Docker precisam do Docker com Compose.

## docker compose up --build --detach --wait

Constrói a imagem, cria as tabelas e só termina quando a API está pronta.

**Sintaxe**

```bash
docker compose up --build --detach --wait
```

**Exemplo**

```text
(the last lines, shortened)
 Container stockhouse-migrate-1 Exited
 Container stockhouse-database-1 Healthy
 Container stockhouse-api-1 Healthy
```

**Cuidado:** Sem `--build`, o Compose usa a imagem que já existe, e a sua última mudança não está nela.

**Aprenda:** [Tudo com um comando](../../modules/m07/everything-with-one-command/README.pt-BR.md) · [Documentação](https://docs.docker.com/reference/cli/docker/compose/up/)

## docker compose down

Para e remove os containers e a rede. Os dados ficam no volume.

**Sintaxe**

```bash
docker compose down
```

**Exemplo**

```bash
docker compose down             # the data stays
docker compose down --volumes   # the practice data is deleted too
```

**Cuidado:** Nada traz de volta o que `--volumes` apaga. Nunca use na loja.

**Aprenda:** [Tudo com um comando](../../modules/m07/everything-with-one-command/README.pt-BR.md) · [Documentação](https://docs.docker.com/reference/cli/docker/compose/down/)

## service_completed_successfully

Faz a API esperar a migração terminar sem erro. Se a migração falha, a nova versão não começa.

**Sintaxe**

```yaml
depends_on:
  SERVICE:
    condition: service_completed_successfully
```

**Exemplo**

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

**Cuidado:** A forma curta de `depends_on` espera só o início. Um banco que iniciou ainda pode recusar conexões.

**Aprenda:** [Quando migrar](../../modules/m07/when-to-migrate/README.pt-BR.md) · [Documentação](https://docs.docker.com/compose/how-tos/startup-order/)

## USER

Executa o serviço sem root, para que um defeito do serviço tenha menos poder dentro do container.

**Sintaxe**

```text
USER UID:GID
```

**Exemplo**

```text
Dockerfile:  USER 10001:10001

docker compose exec api id -u
10001
```

**Cuidado:** O que vem antes de `USER` ainda roda como root, então coloque-o depois da instalação dos pacotes. Use um número, que qualquer pessoa consegue verificar.

**Aprenda:** [Uma imagem para o Stockhouse](../../modules/m07/an-image-for-stockhouse/README.pt-BR.md) · [Documentação](https://docs.docker.com/reference/dockerfile/#user)

## .dockerignore

Decide o que pode chegar à construção da imagem. Este deixa tudo de fora e só permite o que a imagem precisa.

**Sintaxe**

```text
*
!WHAT THE IMAGE NEEDS
```

**Exemplo**

```text
*
!alembic.ini
!app
!migrations
!requirements/runtime.txt
**/__pycache__
```

**Cuidado:** Uma lista do que excluir esquece o próximo arquivo secreto. Com uma lista do que permitir, um arquivo novo fica de fora por padrão.

**Aprenda:** [Uma imagem para o Stockhouse](../../modules/m07/an-image-for-stockhouse/README.pt-BR.md) · [Documentação](https://docs.docker.com/build/concepts/context/#dockerignore-files)

## pip install --require-hashes

Instala exatamente os pacotes travados e para se um arquivo for diferente.

**Sintaxe**

```bash
python -m pip install --require-hashes --only-binary :all: -r FILE
```

**Exemplo**

```bash
python -m pip install --require-hashes --only-binary :all: -r requirements/dev.txt
```

**Cuidado:** Todo pacote precisa de versão e hash, inclusive os que outro pacote traz. Não edite `requirements/dev.txt` à mão: mude `requirements/dev.in` e trave de novo.

**Aprenda:** [Preparar o ambiente](../../modules/m00/preparing-the-environment/README.pt-BR.md) · [Documentação](https://pip.pypa.io/en/stable/topics/secure-installs/)

## needs

Ordena os jobs do pipeline. A imagem só é construída quando os testes e as migrações passaram.

**Sintaxe**

```yaml
jobs:
  JOB:
    needs: OTHER JOB
```

**Exemplo**

```yaml
# .github/workflows/pipeline.yml, shortened
jobs:
  tests:
    name: Tests and migrations
  image:
    name: Image from a clean copy
    needs: tests
```

**Cuidado:** Quando o primeiro job falha, o segundo é pulado e não prova nada. Leia a primeira falha, não a última linha.

**Aprenda:** [O pipeline do projeto](../../modules/m07/the-project-pipeline/README.pt-BR.md) · [Documentação](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idneeds)

## git tag

Dá a um commit o nome de uma versão. No Stockhouse, enviar a tag inicia o workflow que publica a imagem.

**Sintaxe**

```bash
python tools/version.py vX.Y.Z
git tag vX.Y.Z
git push origin vX.Y.Z
```

**Exemplo**

```text
python tools/version.py v1.0.0
1.0.0

python tools/version.py v1.0.1
app/__init__.py says 1.0.0, and the tag says 1.0.1
```

**Cuidado:** Confira antes de criar a tag e nunca mova uma tag que já foi enviada. Uma correção é um novo número.

**Aprenda:** [Do commit à versão](../../modules/m07/from-commit-to-version/README.pt-BR.md) · [Documentação](https://git-scm.com/docs/git-tag)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Padrões de teste](../testing-patterns/README.pt-BR.md) · [Próxima: Logs e diagnóstico](../logs-and-diagnosis/README.pt-BR.md)
