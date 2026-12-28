# Plataformas y versiones

[English](0010-platform-compatibility.md) · [Português](0010-platform-compatibility.pt-BR.md) · [Español](0010-platform-compatibility.es.md)

**Estado:** propuesta en el PR de fundación y aceptada solo con su squash autorizado.

CI verifica Python 3.12 en los runners `ubuntu-latest` y `windows-latest` de GitHub. La guía enseña PostgreSQL 17: la imagen fijada en Ubuntu y, en Windows, la versión que trae el runner, que era la 17 cuando se escribió este registro. Las etiquetas de los runners y sus programas cambian con el tiempo, así que un resultado vale para la fecha de su ejecución. Los contenedores Linux se verifican solo en Ubuntu. macOS, las máquinas ARM y otras versiones de PostgreSQL no se prueban en CI, y la guía lo indica. Los comandos se muestran en Bash y PowerShell cuando son distintos.

Los cambios pasan por un ADR revisado, y las versiones anteriores se conservan.
