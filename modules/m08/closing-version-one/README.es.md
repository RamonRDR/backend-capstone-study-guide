# Cerrar la versión 1.0.0

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Comparar la entrega con el primer plan y decir qué falta, con los motivos

## Prerrequisitos

[Revisión con rúbrica](../review-with-a-rubric/README.es.md), con los cambios pequeños de la revisión hechos y en commits.

## Conceptos

Un proyecto sin final está "casi listo" durante meses. Cerrarlo es una decisión, y tiene tres partes: comparar lo que se pidió con lo que se entregó, decir lo que falta y fijar la versión.

La comparación usa la lista de [Escribir requisitos](../../m01/requirements/README.es.md), línea por línea, y un "sí" necesita una prueba que alguien pueda ejecutar. "En parte" es una buena respuesta cuando es verdad.

Lo que falta recibe tres columnas: quién lo siente, por qué falta y antes de qué debe existir. "Trabajo futuro" no tiene ninguna, así que esconde el problema.

El número 1.0.0 no quiere decir "perfecto". En el [versionado semántico](https://semver.org/), antes de él todo puede cambiar, y él define la API pública. Desde aquí, un cliente puede confiar en el contrato, y un cambio que rompe va a `/v2`. Esa promesa es el costo del número.

## Ejemplos

Tres líneas de la comparación, como quedan para el Stockhouse de esta guía:

| ID | Pedido | Entregado | Prueba |
|---|---|---|---|
| R3 | No dejar nunca un saldo por debajo de cero | Sí | `test_rules.py`, `test_stock.py` |
| Q1 | 20 retiros al mismo tiempo, 5 unidades, exactamente 5 funcionan | Sí | `test_simultaneous.py` |
| Q3 | Una persona nueva inicia el servicio en 15 minutos | En parte | Quien lo escribió siguió el README en una copia limpia. Nadie nuevo lo ha intentado |

Ahora la versión. En `app/__init__.py`, escribe `1.0.0`. Cambia la primera línea de `app/main.py`, copia el archivo de Compose cuyo ejemplo todavía nombra la 0.6 y pregunta a las herramientas qué no coincide:

```python
"""Stockhouse 1.0: the stock of Lumen Supplies, with logs that follow each request."""
```

```bash
cp ../backend-capstone-study-guide/stockhouse/1.0/compose.shop.yaml .
python tools/version.py
python tools/contract.py
```

## Resultados esperados

Ejecutado en Linux con PostgreSQL 17 en Docker:

```text
app/__init__.py says 1.0.0, and contract.json says 0.6.0
app/__init__.py says 1.0.0, and the first entry of CHANGELOG.md says 0.6.0
0 breaking change(s).
```

Ninguna operación cambió desde la 0.6, así que `python tools/contract.py save` es seguro, y `git diff contract.json` muestra una línea:

```diff
-    "version": "0.6.0"
+    "version": "1.0.0"
```

Esto también muestra un límite. `X-Request-ID` es nuevo, los clientes pueden empezar a depender de él, y ese archivo no lo conoce. Su promesa vive solo en el texto de `docs/api.md` y en una prueba.

## Errores comunes

Añadir "solo una cosa más" durante el cierre: entra sin revisión, en el peor día. Borrar el primer plan para que sea igual al resultado: las diferencias son lo que aprendiste. Escribir "sí" junto a un requisito que nadie probó. Corregir algo en la 1.0.0 después de entregarla: la corrección es la 1.0.1.

## Seguridad

La 1.0.0 no es un permiso para abrir el servicio en una red. No hay HTTPS ni límite de inicios de sesión equivocados, y ambos deben existir antes de que otra máquina se conecte. Escríbelo donde el cliente lo lee, y no solo en `docs/security.md`.

## Actividad guiada

1. Escribe `docs/closing.md` a partir de tus `docs/requirements.md` y `docs/plan.md`, con cuatro partes: cada requisito con su prueba, qué cambió del primer plan y por qué, qué falta y qué harías de otra manera.
2. Escribe la entrada de la 1.0.0 en `CHANGELOG.md`, como la primera, con el título en el formato de las otras. Decide qué entra preguntando quién la lee: alguien que usa el servicio o lo cuida. Actualiza `docs/api.md`, `docs/security.md`, `docs/testing.md` y la tabla de regreso en `docs/delivery.md`.
3. Reinicia el servicio, con la base de datos migrada y los datos de ejemplo, y ejecuta las comprobaciones finales. El verificador registra un producto `CHECK-` cada vez:

```bash
python tools/version.py v1.0.0
python -m pytest -q
python tools/judge.py
python ../backend-capstone-study-guide/practice/check.py 1.0
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/1.0/app app
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/1.0/tests tests
```

4. Haz el commit. La etiqueta `v1.0.0`, un repositorio público y una imagen publicada son tu elección, como en [Del commit a la versión](../../m07/from-commit-to-version/README.es.md), y el proyecto está completo sin ellos. Después busca la frase que escribiste en [Qué es un capstone](../../m00/what-is-a-capstone/README.es.md), sobre lo que debía demostrar tu proyecto. ¿Lo demuestra? Escribe la respuesta en tres frases: qué demuestra, cómo alguien puede comprobarlo y qué no demuestra.

Compara con la [respuesta](../answers/README.es.md#cerrar-la-versión-100).

## Resumen

Cerrar es comparar, admitir y fijar el número. Cada requisito tiene una prueba o un "en parte" honesto, cada punto que falta tiene un momento, y 1.0.0 es una promesa sobre el contrato. Tu Stockhouse ya está en la 1.0.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Revisión con rúbrica](../review-with-a-rubric/README.es.md)
