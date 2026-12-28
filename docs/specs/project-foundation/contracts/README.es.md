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

Doce categorías, con 100 registros en total. Los campos de cada registro se definen en el Sprint 5.

## Stockhouse

[Stockhouse](../../../../stockhouse/0.1/app/main.py) 0.1 lee `STOCKHOUSE_DATABASE_URL`, que debe empezar con `postgresql+psycopg://`; sin ella el servicio no inicia, y el error nunca muestra el valor. `GET /health` devuelve 200 y la versión mientras el proceso está vivo. `GET /ready` devuelve 200 cuando PostgreSQL responde y 503 cuando no responde, y se recupera sin reiniciar. La versión tiene una sola fuente, `app/__init__.py`, y empieza con el nombre de la carpeta del hito. Los hitos siguientes amplían este contrato.

## Learning Hub

El consumidor, el lock y los casos negativos llegan en el Sprint 7.
