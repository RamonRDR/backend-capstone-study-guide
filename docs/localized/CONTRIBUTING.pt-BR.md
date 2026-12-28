# Como contribuir

[English](../../CONTRIBUTING.md) · [Português](CONTRIBUTING.pt-BR.md) · [Español](CONTRIBUTING.es.md)

Todo PR passa pelos mesmos gates: escopo aprovado, base conferida, branch focada, implementação com testes, logs do Actions lidos no HEAD exato, Codex Review no HEAD exato, achados corrigidos e revalidados, auditoria final separada, autorização explícita do squash e conferência da `main` depois do merge. Sem push direto na `main`, auto-merge, bypass, force push ou conversa de revisão sem resolver. Sinal verde não é autorização, e nenhum check é desativado para fazer merge. Os commits usam Conventional Commits em inglês e o e-mail noreply do mantenedor.

Um PR pode reunir os módulos de um mesmo sprint, com pelo menos um commit por módulo. Colaboradores podem escrever em paralelo, cada um em sua pasta; um só integrador altera os arquivos comuns, revisa o conjunto e responde pelo PR.

## Verificações

Você precisa do Python 3.12 e do Git. Estas usam só a biblioteca padrão:

```bash
python scripts/validate.py
python -m scripts.validate_curriculum
python -m unittest discover -s tests -v
```

Para testar e executar o Stockhouse, instale os pacotes travados em um ambiente virtual e escolha de onde vem o PostgreSQL: `compose` usa o Docker, e `native` usa o PostgreSQL instalado na sua máquina (defina `PGBIN` com a pasta `bin` dele se ele não for encontrado).

```bash
python -m pip install --require-hashes -r stockhouse/requirements/dev.txt
python -m scripts.project_smoke compose
```

O mesmo comando prova o verificador dos marcos, `practice/check.py`, contra os defeitos de `practice/defects`.
