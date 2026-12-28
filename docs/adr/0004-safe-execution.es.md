# Ejecución segura

[English](0004-safe-execution.md) · [Português](0004-safe-execution.pt-BR.md) · [Español](0004-safe-execution.es.md)

**Estado:** propuesta en el PR de fundación y aceptada solo con su squash autorizado.

La práctica usa una empresa ficticia, personas inventadas y bases de datos desechables en el equipo del propio estudiante. La base de datos de práctica escucha solo en ese equipo, y su contraseña pública no protege nada. Un comando que borra datos indica exactamente qué borra, y la guía avisa antes. Un ejemplo con un defecto plantado se marca en el archivo y junto a su enlace, y siempre tiene su versión corregida, a su lado o en una lección posterior que su propia lección indica. CI ejecuta solo el código fijo versionado en este repositorio, nunca código de estudiantes, con permiso de solo lectura, y no deja contenedores, redes ni volúmenes.

Los cambios pasan por un ADR revisado, y las versiones anteriores se conservan.
