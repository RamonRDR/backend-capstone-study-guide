# Paquetes, imágenes y versiones fijadas

[English](0003-dependency-policy.md) · [Português](0003-dependency-policy.pt-BR.md) · [Español](0003-dependency-policy.es.md)

**Estado:** propuesta en el PR de fundación y aceptada solo con su squash autorizado.

Stockhouse usa solo herramientas que las etapas anteriores de la ruta ya enseñan: FastAPI, SQLAlchemy, Psycopg, Alembic, pytest, PostgreSQL, Docker Compose y GitHub Actions. Todos los hitos comparten un solo conjunto de paquetes bloqueados en `stockhouse/requirements`, con versiones exactas y hashes para Linux y Windows. Un hito que construye una imagen trae una copia de esa carpeta, porque una imagen se construye a partir de una sola carpeta, y una prueba mantiene iguales las copias. Un paquete entra en el bloqueo solo en el sprint que lo usa. Las imágenes se fijan por etiqueta y digest SHA-256, y las actions por el SHA completo del commit. Los validadores y sus pruebas usan solo la biblioteca estándar de Python. Las versiones se revisan antes de cada release, y una actualización es un PR enfocado.

Los cambios pasan por un ADR revisado, y las versiones anteriores se conservan.
