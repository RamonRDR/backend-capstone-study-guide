# Límites de ejecución

[English](0008-runtime-boundaries.md) · [Português](0008-runtime-boundaries.pt-BR.md) · [Español](0008-runtime-boundaries.es.md)

**Estado:** propuesta en el PR de fundación y aceptada solo con su squash autorizado.

Toda lección se puede leer sin instalar nada y muestra los comandos y los resultados como texto. La práctica ocurre en el equipo del estudiante, con PostgreSQL en un contenedor o instalado directamente. Solo las lecciones de contenedores de M07 necesitan Docker. Cada lección indica cómo se comprobó su ejemplo: ejecutado en CI, ejecutado localmente o solo analizado. Este repositorio nunca inicia en GitHub el workflow que publica la imagen y la release del estudiante, y la lección lo indica.

La guía nunca llama servidor de producción al entorno local. Frontend, microservicios, colas, Redis, proveedores de nube, Kubernetes y servicios de pago están fuera del alcance. La seguridad avanzada pertenece a una etapa posterior de la ruta. No hay simulador, ejecución alojada, corrección por IA ni entrevistador por IA.

Los cambios pasan por un ADR revisado, y las versiones anteriores se conservan.
