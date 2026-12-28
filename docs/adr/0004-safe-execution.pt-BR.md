# Execução segura

[English](0004-safe-execution.md) · [Português](0004-safe-execution.pt-BR.md) · [Español](0004-safe-execution.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

A prática usa uma empresa fictícia, pessoas inventadas e bancos descartáveis na máquina do próprio aluno. O banco de prática escuta só nessa máquina, e a senha pública dele não protege nada. Um comando que apaga dados diz exatamente o que apaga, e o guia avisa antes. Um exemplo com defeito plantado é marcado no arquivo e ao lado do link e sempre tem a versão corrigida, ao lado dele ou em uma aula posterior que a própria aula indica. O CI executa só o código fixo versionado neste repositório, nunca código de aluno, com permissão só de leitura, e não deixa container, rede ou volume para trás.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
