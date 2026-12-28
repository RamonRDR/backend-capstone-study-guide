# Entrega para Learning Hub

[English](handoff.md) · [Português](handoff.pt-BR.md) · [Español](handoff.es.md)

Esta página explica cómo un sitio puede usar el contenido de esta guía de forma segura. **Estado: ninguna integración está activa.** Ningún sitio usa este contenido todavía.

## Qué recibe el sitio

- El [contrato](../../integration/contract.json) indica la guía, los idiomas, los archivos de datos y las rutas congeladas.
- El [manifiesto](../../curriculum/manifest.json) lista los 12 módulos y las 96 entradas en orden, con ID que nunca cambian. El [esquema](../../schemas/curriculum-manifest.schema.json) dice qué campos existen.
- Los archivos JSON en [assessments](../../assessments/quizzes.json) guardan los quizzes, desafíos, preguntas y entrevistas simuladas. Las respuestas vienen en los mismos archivos, así que el sitio debe ocultarlas hasta que la persona las pida.
- Las lecciones, los proyectos y la referencia son páginas Markdown en tres idiomas.

Los archivos fuera de las rutas congeladas, como esta página y el README principal, no forman parte del snapshot. Un enlace a uno de ellos debe abrirse en GitHub.

## Reglas para el consumidor

1. Usa un SHA de commit completo. Se rechaza una rama, una etiqueta o un SHA corto.
2. Guarda el lock en el consumidor, fuera de este repositorio. Registra el commit, el árbol y el ID de Git, el SHA-256 y el tamaño de cada archivo.
3. Lee los archivos desde Git y rechaza enlaces simbólicos, submódulos, rutas inseguras y archivos que falten, sobren o hayan cambiado.
4. Valida los datos con tus propias copias del contrato, del esquema y de los validadores, nunca con las del snapshot.
5. Nunca ejecutes código del snapshot. `local_only` significa que la persona ejecuta el código en su propia computadora. El sitio solo lo muestra.
6. Trata el Markdown como texto no confiable: no aceptes HTML ni scripts que vengan de él.
7. Activa un snapshot solo cuando pasen todas las comprobaciones, y guarda el anterior.

El lock demuestra que el contenido es el que se aprobó. No demuestra que el contenido sea bueno, así que una persona lo revisa antes de aprobar el lock.

## El consumidor de referencia

El [script](../../scripts/consumer.py) sigue estas reglas solo con Python 3.12 y Git. Ejecútalo desde una copia confiable de este repositorio. `GUIDE` es un clon que tiene el commit, y `STORE` es una carpeta del consumidor:

```text
python -m scripts.consumer lock GUIDE COMMIT > lock.json
python -m scripts.consumer check GUIDE lock.json
python -m scripts.consumer activate GUIDE lock.json STORE
python -m scripts.consumer rollback STORE
```

- `lock` describe un commit. No lo aprueba.
- `check` compara el commit con el lock y valida el contenido.
- `activate` comprueba, guarda el snapshot y solo entonces lo activa. Si una comprobación falla, el snapshot activo sigue siendo el mismo.
- `rollback` comprueba de nuevo el snapshot anterior y lo activa.

Las [pruebas](../../tests/test_consumer.py) muestran qué se rechaza. Un sitio puede usar otro lenguaje, siempre que rechace los mismos casos.

## Antes de una integración

- [ ] La versión 1.0.0 está publicada, y su commit es el del lock
- [ ] Una persona revisó el contenido y aprobó el lock
- [ ] El sitio rechaza los casos de las pruebas
- [ ] Los tres idiomas, el orden, los enlaces y las respuestas ocultas se comprobaron en el sitio
- [ ] La vuelta al snapshot anterior se probó en el sitio

Cada actualización del contenido repite esta lista con un commit nuevo y un lock nuevo. Un cambio en la estructura de los datos necesita un nuevo `schemaVersion` y un [ADR](../adr/0007-integration-contract.es.md) revisado.
