# Limites de execução

[English](0008-runtime-boundaries.md) · [Português](0008-runtime-boundaries.pt-BR.md) · [Español](0008-runtime-boundaries.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

Toda aula pode ser lida sem instalar nada e mostra os comandos e os resultados em texto. A prática acontece na máquina do aluno, com o PostgreSQL em container ou instalado diretamente. Só as aulas de container do M07 precisam do Docker. Cada aula diz como o exemplo dela foi conferido: executado no CI, executado localmente ou só analisado. O workflow que publica a imagem e a release do aluno nunca é iniciado no GitHub por este repositório, e a aula diz isso.

O guia nunca chama o ambiente local de servidor de produção. Frontend, microsserviços, filas, Redis, provedores de nuvem, Kubernetes e serviços pagos estão fora do escopo. Segurança avançada pertence a uma etapa posterior da trilha. Não há simulador, execução hospedada, correção por IA nem entrevistador por IA.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
