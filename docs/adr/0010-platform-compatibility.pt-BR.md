# Plataformas e versões

[English](0010-platform-compatibility.md) · [Português](0010-platform-compatibility.pt-BR.md) · [Español](0010-platform-compatibility.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

O CI verifica Python 3.12 nos runners `ubuntu-latest` e `windows-latest` do GitHub. O guia ensina o PostgreSQL 17: a imagem fixada no Ubuntu e, no Windows, a versão que o runner traz, que era a 17 quando este registro foi escrito. Os rótulos dos runners e os programas deles mudam com o tempo, então um resultado vale para a data da execução. Containers Linux são verificados só no Ubuntu. macOS, máquinas ARM e outras versões do PostgreSQL não são testados no CI, e o guia diz isso. Os comandos aparecem em Bash e PowerShell quando são diferentes.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
