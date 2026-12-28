# Instruções para agentes

[English](../../AGENTS.md) · [Português](AGENTS.pt-BR.md) · [Español](AGENTS.es.md)

Todo PR passa pelos mesmos gates: escopo aprovado, base conferida, branch focada, implementação com testes, logs do Actions lidos no HEAD exato, Codex Review no HEAD exato, achados corrigidos e revalidados, auditoria final separada, autorização explícita do squash e conferência da `main` depois do merge. Sem push direto na `main`, auto-merge, bypass, force push ou conversa de revisão sem resolver. Sinal verde não é autorização, e nenhum check é desativado para fazer merge. Os commits usam Conventional Commits em inglês e o e-mail noreply do mantenedor.

Um PR pode reunir os módulos de um mesmo sprint, com pelo menos um commit por módulo. Colaboradores podem escrever em paralelo, cada um em sua pasta; um só integrador altera os arquivos comuns, revisa o conjunto e responde pelo PR.

- Leia a [constituição](../specs/project-foundation/constitution.pt-BR.md), a [especificação](../specs/project-foundation/specification.pt-BR.md) e o [mapa de sobreposição](../specs/project-foundation/overlap-map.pt-BR.md) antes de escrever conteúdo.
- Os validadores e os testes deles usam só a biblioteca padrão do Python.
- As actions são fixadas pelo SHA completo do commit, com permissão só de leitura por padrão.
- Mantenha os três idiomas iguais em objetivos, sequência, código e resultados.
- Toda atividade é publicada com resposta ou solução comentada, nos três idiomas.
- Use dados fictícios. Nada de credenciais reais, dados pessoais, serviços pagos ou links privados.
- Código de aluno nunca roda no CI.
- Toda pasta `stockhouse/<marco>` funciona sozinha. Faça em todos os marcos, no mesmo PR, uma correção que vale para vários.
- Marque um exemplo com defeito plantado no arquivo e ao lado do link.
- Diga como cada exemplo foi conferido: executado no CI, executado localmente ou só analisado.
- Informe tudo o que não foi verificado.
- Os quatro nomes de checks em `.github/workflows/quality.yml` são exigidos pelo ruleset. Não os renomeie.
