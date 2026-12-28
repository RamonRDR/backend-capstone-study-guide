# Stockhouse y sus hitos

[English](0005-stockhouse-project.md) · [Português](0005-stockhouse-project.pt-BR.md) · [Español](0005-stockhouse-project.es.md)

**Estado:** propuesta en el PR de fundación y aceptada solo con su squash autorizado.

Un solo proyecto atraviesa toda la guía: Stockhouse, la API de inventario de una empresa ficticia con más de un almacén. Tiene siete hitos, de 0.1 a 0.6 y 1.0. Cada uno es una copia completa en su propia carpeta, `stockhouse/<hito>`, que inicia, llega a PostgreSQL y supera sus propias pruebas. El hito terminado es la solución de sus módulos y el punto de partida de los siguientes, así que el estudiante puede comparar o retomar en cualquier momento.

Las copias repiten código a propósito. El estudiante lee una carpeta, no un historial de parches, y CI ejecuta todos los hitos en cada PR, así que un hito antiguo no se estropea en silencio. La alternativa, una sola aplicación con etiquetas o parches, ocuparía menos espacio, pero ocultaría el estado que describe la lección. Una corrección que afecta a varios hitos se hace en todos en el mismo PR.

Stockhouse usa PostgreSQL desde el primer hito, porque las peticiones simultáneas y las migraciones se comportan de otra manera en SQLite. No copia los proyectos de inventario de las otras guías.

Los cambios pasan por un ADR revisado, y las versiones anteriores se conservan.
