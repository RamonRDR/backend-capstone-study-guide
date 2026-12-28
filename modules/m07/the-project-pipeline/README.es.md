# El pipeline del proyecto

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Crear un pipeline que prueba, comprueba la migración y construye la imagen en cada pull request

## Prerrequisitos

[Cuándo migrar](../when-to-migrate/README.es.md), con todo en commits y todas las pruebas pasando. No hace falta una cuenta de GitHub. Los pasos del primer job se ejecutan con Python, y los de la imagen necesitan Docker.

## Conceptos

Ya tienes buenas comprobaciones. Se ejecutan cuando te acuerdas, en la máquina que tiene todo, con archivos que quizá olvidaste poner en el commit. Un pipeline ejecuta los mismos comandos, en cada cambio, en una máquina que solo tiene lo que está en el repositorio.

Así que no empieces por la herramienta. Empieza por la frase "este cambio puede entrar en `main`" y pregunta qué debe demostrarse:

| Orden | Prueba | Comando |
|---:|---|---|
| 1 | Los paquetes bloqueados se instalan | `pip install --require-hashes` |
| 2 | Las migraciones crean lo que los modelos describen | `alembic upgrade head`, `alembic check` |
| 3 | Las reglas, el contrato y las filas de versiones antiguas sobreviven | `pytest`, con un PostgreSQL real |
| 4 | La imagen inicia desde una copia limpia, y no como root | `docker compose up --build --detach --wait` |

El orden sigue a quien lee un resultado en rojo. Una migración equivocada también rompería muchas pruebas, así que va antes de ellas y da un nombre claro. La imagen va al final, porque es la más lenta de explicar. El precio de cada paso se paga en cada cambio, así que un paso solo entra si su fallo impediría el merge.

## Ejemplos

Copia el workflow. Tiene un paso que necesita una herramienta de la próxima lección, así que borra estas dos líneas por ahora:

```bash
mkdir .github
mkdir .github/workflows
cp ../backend-capstone-study-guide/stockhouse/0.6/.github/workflows/pipeline.yml .github/workflows/
```

```diff
-      - name: The version is the same everywhere
-        run: python tools/version.py
```

Lee el resto y encuentra tres protecciones: `permissions: contents: read`, las actions fijadas por su commit completo y `persist-credentials: false`. Un cambio propuesto por otra persona ejecuta allí su propio código, así que la máquina no debe tener nada que robar.

Haz el commit. Ahora sé el pipeline: una copia limpia y los mismos comandos en el mismo orden. Usa un `.env` como el de [Todo con un comando](../everything-with-one-command/README.es.md) y el entorno que ya está activo:

```bash
git clone . ../stockhouse-clean
cd ../stockhouse-clean
python -m alembic upgrade head
python -m alembic check
python -m pytest -q
docker compose up --build --detach --wait
docker compose exec -T api id -u
```

## Resultados esperados

Ejecutado en Linux con PostgreSQL 17 en Docker, acortado. El número de pruebas depende de las que añadiste:

```text
No new upgrade operations detected.
182 passed in 15.34s
 Container stockhouse-clean-api-1 Healthy
10001
```

El archivo del workflow se comprobó con el programa actionlint, y sus pasos se ejecutaron uno por uno, como aquí. El repositorio de esta guía nunca lo inicia en GitHub: está hecho para el tuyo. Si publicas `my-stockhouse`, se ejecuta en cada pull request. La [documentación de GitHub](https://docs.github.com/en/billing/concepts/product-billing/github-actions) dice que los runners estándar son gratuitos en repositorios públicos y que los privados tienen una cuota mensual. Publicar es elección tuya, y nada aquí depende de eso.

## Errores comunes

Comandos que solo existen en el pipeline: cuando uno falla, nadie puede repetirlo en casa. Un paso con "continue on error": está en rojo y no dice nada. Un job llamado "CI" que hace todo: el nombre no dice qué se rompió. Repetir una ejecución en rojo hasta que salga verde: mejor lee el primer fallo.

## Seguridad

El pipeline solo usa la contraseña pública de práctica, con una base de datos que vive unos minutos. Nunca le des los secretos de la tienda para "probar mejor". Su log lo puede leer todo el que ve el repositorio.

## Actividad guiada

En `stockhouse-clean`, haz cada cambio por separado. Predice **el primer paso que se pone en rojo**, o que ninguno lo hace. Después ejecuta los pasos y deshaz el cambio con `git restore .`.

1. Alguien añadió `unit: Mapped[str | None] = mapped_column(String(20))` a `Product`, en `app/models.py`. La migración también existe, y en la máquina de esa persona todo pasa. Allí, `git status` muestra `?? migrations/versions/0005_product_unit.py`.
2. `import httpx2` al inicio de `app/errors.py`, porque el paquete está instalado.
3. La línea `USER` desaparece del `Dockerfile`.
4. En `list_products`, en `app/catalog.py`, una primera línea `__import__("time").sleep(0.5)`.

5. `tools/judge.py` no está en el workflow. Mídelo en tu proyecto y decide: ¿en cada cambio, antes de una entrega o nunca? Escribe el motivo en `docs/testing.md`.

Elimina la copia limpia como antes. Compara con la [respuesta](../answers/README.es.md#el-pipeline-del-proyecto). Para un primer pipeline, paso a paso, mira [el laboratorio de pipeline](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/ci-cd/10-integrated-quality-pipeline-lab/README.es.md).

## Resumen

Un pipeline es una lista de pruebas, en el orden que mejor explica un fallo. Ejecuta los comandos que puedes ejecutar en casa, en una copia que solo tiene el repositorio. Lo que no está en la lista no está demostrado.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Cuándo migrar](../when-to-migrate/README.es.md) · [Siguiente: Del commit a la versión](../from-commit-to-version/README.es.md)
