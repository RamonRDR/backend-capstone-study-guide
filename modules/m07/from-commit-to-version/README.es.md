# Del commit a la versión

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Conectar la versión, el changelog, la etiqueta y la imagen de una entrega

## Prerrequisitos

[El pipeline del proyecto](../the-project-pipeline/README.es.md), con todo en commits. Las herramientas solo necesitan Python. El último comando del ejemplo necesita Docker.

## Conceptos

Marina dice: "desde ayer, el login me rechaza". ¿Qué versión está activa? `GET /health` dice `0.6.0`. Ahora necesitas ir de ese número al código, a la imagen y a lo que le contaste a la gente sobre ella. Si cada lugar tiene su propio número, la primera hora se va en averiguar qué está activo.

Así que la versión se escribe en un lugar, `app/__init__.py`, y todos los demás la repiten:

| Lugar | La pregunta que responde |
|---|---|
| `contract.json` | ¿Qué se prometió a quien usa la API? |
| `CHANGELOG.md` | ¿Qué cambió para quien usa o ejecuta el servicio? |
| La etiqueta, `v0.6.0` | ¿Qué commit es? |
| La imagen, `stockhouse:0.6.0` | ¿Qué se ejecuta exactamente? |

Las personas olvidan repetir, así que un programa compara: `tools/version.py`. Y una versión que se entregó [nunca cambia](https://semver.org/): una corrección es un número nuevo. El costo es un poco de disciplina antes de cada entrega y algunos números "gastados" en errores pequeños. Los números son gratis.

## Ejemplos

Trae la herramienta, su prueba y el historial de las versiones antiguas. En `app/__init__.py`, cambia la versión a `0.6.0`. En `CHANGELOG.md`, borra toda la entrada de 0.6.0, porque vas a escribir la tuya. Después ejecuta la herramienta:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/tools/version.py tools/
cp ../backend-capstone-study-guide/stockhouse/0.6/tests/test_version.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.6/CHANGELOG.md .
python tools/version.py
```

Repara los dos lugares. El contrato primero, porque la comparación dice lo que el changelog debe admitir. Después escribe la entrada, encima de la de 0.5.0:

```bash
python tools/contract.py
python tools/contract.py save
```

```markdown
## 0.6.0, 2026-12-28

- **Whoever runs it must act:** the public practice password is accepted only with
  `STOCKHOUSE_ENVIRONMENT=practice`. Without that word, the service stops at startup.
- No operation of the API changed.
```

Ejecuta `python tools/version.py` otra vez y haz el commit. Ahora construye la imagen y dale también el commit. Funciona en Bash y en PowerShell:

```bash
docker build --tag stockhouse:0.6.0 --label "org.opencontainers.image.revision=$(git rev-parse HEAD)" .
docker inspect stockhouse:0.6.0 --format "{{json .Config.Labels}}"
```

## Resultados esperados

La primera ejecución de la herramienta, la comparación del contrato, la segunda ejecución y la etiqueta de la imagen, en Linux:

```text
app/__init__.py says 0.6.0, and contract.json says 0.5.0
app/__init__.py says 0.6.0, and the first entry of CHANGELOG.md says 0.5.0

0 breaking change(s).

0.6.0

{"org.opencontainers.image.revision":"e0b8b7c579c917c24b4c482fc510904d40334d51"}
```

Desde una imagen activa, ahora llegas al commit sin preguntar a nadie.

## Errores comunes

Copiar la lista de commits al changelog: "refactor settings" no le dice nada a Marina. Esconder en medio de la lista lo que obliga a alguien a actuar: eso va primero. Llamar `latest` a la imagen: mañana el mismo nombre es otra cosa. "The suite must pass before it can be judged": tu `judge.py` antiguo no copia `CHANGELOG.md`, que una prueba lee ahora. Trae el nuevo.

## Seguridad

El changelog es público si el repositorio lo es. Di que se corrigió una debilidad y qué hacer, sin dar la receta contra quien todavía no actualizó. El workflow de la release recibe permiso de escritura solo en el job que publica, y en ningún otro lugar.

## Actividad guiada

1. Trae el resto: copia `tools/judge.py`, `app/main.py`, que solo cambia su primera línea, y los dos archivos de `.github/workflows`. En `tools/defects.json`, añade los dos defectos nuevos del hito después de los tuyos: "two versions migrate at the same time" y "the shop accepts the public password".
2. Lee `release.yml`. Predice qué responde `python tools/version.py` con cada uno de estos nombres y qué releases se detendrían: `v0.6.0`, `0.6.0`, `v0.6`, `v0.5.0`. Después ejecútalos.
3. Completa tu entrada. Para cada hecho, decide si entra y escríbelo con las palabras de quien lee: el servicio se ejecuta desde una imagen sin root; la dirección puede venir de un archivo; el seed rechaza la tienda; un bloqueo en `env.py`; el pipeline existe; una prueba cambió de nombre.
4. Una hora después de una release, encuentras un error en ella. Alguien propone: "borra la etiqueta, corrige y crea la misma etiqueta otra vez; nadie la vio". Responde.

No crees la etiqueta todavía: dos lecciones más prueban esta versión. Compara con la [respuesta](../answers/README.es.md#del-commit-a-la-versión). Para las herramientas de una release, mira [gestión de releases](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/professional-workflows/12-release-management/README.es.md).

## Resumen

Un número, escrito una vez y repetido por el contrato, el changelog, la etiqueta y la imagen. Un programa rechaza la entrega cuando no coinciden, y lo que se entregó nunca cambia.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: El pipeline del proyecto](../the-project-pipeline/README.es.md) · [Siguiente: Volver a una versión anterior](../going-back/README.es.md)
