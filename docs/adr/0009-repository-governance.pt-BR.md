# Governança do repositório e CI

[English](0009-repository-governance.md) · [Português](0009-repository-governance.pt-BR.md) · [Español](0009-repository-governance.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

Todo PR passa pelos mesmos gates: escopo aprovado, base conferida, branch focada, implementação com testes, logs do Actions lidos no HEAD exato, Codex Review no HEAD exato, achados corrigidos e revalidados, auditoria final separada, autorização explícita do squash e conferência da `main` depois do merge. Sem push direto na `main`, auto-merge, bypass, force push ou conversa de revisão sem resolver. Sinal verde não é autorização, e nenhum check é desativado para fazer merge. Os commits usam Conventional Commits em inglês e o e-mail noreply do mantenedor.

Um PR pode reunir os módulos de um mesmo sprint, com pelo menos um commit por módulo. Colaboradores podem escrever em paralelo, cada um em sua pasta; um só integrador altera os arquivos comuns, revisa o conjunto e responde pelo PR.

O CI tem dois jobs e quatro checks, cada job no Ubuntu e no Windows. `Repository Quality` usa só a biblioteca padrão. `Project Smoke` testa e executa todos os marcos do Stockhouse com um PostgreSQL descartável: no Ubuntu, com o arquivo Compose do guia; no Windows, com o PostgreSQL instalado no runner. As actions são fixadas por SHA, com permissão só de leitura e limite de tempo. O ruleset exige os quatro nomes de checks, então renomear um job trava todos os PRs.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
