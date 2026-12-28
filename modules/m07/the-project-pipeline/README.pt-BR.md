# O pipeline do projeto

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Montar um pipeline que testa, confere a migração e constrói a imagem em cada pull request

## Pré-requisitos

[Quando migrar](../when-to-migrate/README.pt-BR.md), com tudo em commits e todos os testes passando. Não é preciso ter conta no GitHub. Os passos do primeiro job rodam com Python, e os da imagem precisam do Docker.

## Conceitos

Você já tem boas verificações. Elas rodam quando você lembra, na máquina que tem tudo, com arquivos que você pode ter esquecido de colocar no commit. Um pipeline executa os mesmos comandos, a cada mudança, em uma máquina que só tem o que está no repositório.

Então não comece pela ferramenta. Comece pela frase "esta mudança pode entrar na `main`" e pergunte o que precisa ser provado:

| Ordem | Prova | Comando |
|---:|---|---|
| 1 | Os pacotes travados instalam | `pip install --require-hashes` |
| 2 | As migrações criam o que os modelos descrevem | `alembic upgrade head`, `alembic check` |
| 3 | As regras, o contrato e as linhas de versões antigas sobrevivem | `pytest`, com um PostgreSQL real |
| 4 | A imagem inicia a partir de uma cópia limpa, e não como root | `docker compose up --build --detach --wait` |

A ordem segue quem lê um resultado vermelho. Uma migração errada também quebraria muitos testes, então vem antes deles e dá um nome claro. A imagem vem por último, porque é a mais demorada de explicar. O preço de cada passo é pago a cada mudança, então um passo só entra se a falha dele impediria o merge.

## Exemplos

Copie o workflow. Ele tem um passo que precisa de uma ferramenta da próxima aula, então apague estas duas linhas por enquanto:

```bash
mkdir .github
mkdir .github/workflows
cp ../backend-capstone-study-guide/stockhouse/0.6/.github/workflows/pipeline.yml .github/workflows/
```

```diff
-      - name: The version is the same everywhere
-        run: python tools/version.py
```

Leia o resto e encontre três proteções: `permissions: contents: read`, as actions fixadas pelo commit completo e `persist-credentials: false`. Uma mudança proposta por outra pessoa executa ali o código dela, então a máquina não pode ter nada para roubar.

Faça o commit. Agora seja o pipeline: uma cópia limpa e os mesmos comandos na mesma ordem. Use um `.env` como o de [Tudo com um comando](../everything-with-one-command/README.pt-BR.md) e o ambiente que já está ativo:

```bash
git clone . ../stockhouse-clean
cd ../stockhouse-clean
python -m alembic upgrade head
python -m alembic check
python -m pytest -q
docker compose up --build --detach --wait
docker compose exec -T api id -u
```

## Resultados esperados

Executado no Linux com PostgreSQL 17 em Docker, encurtado. O número de testes depende dos que você acrescentou:

```text
No new upgrade operations detected.
182 passed in 15.34s
 Container stockhouse-clean-api-1 Healthy
10001
```

O arquivo do workflow foi conferido com o programa actionlint, e os passos foram executados um a um, como aqui. O repositório deste guia nunca o inicia no GitHub: ele é feito para o seu. Se você publicar `my-stockhouse`, ele roda a cada pull request. A [documentação do GitHub](https://docs.github.com/en/billing/concepts/product-billing/github-actions) diz que os runners padrão são gratuitos em repositórios públicos e que os privados têm uma cota mensal. Publicar é escolha sua, e nada aqui depende disso.

## Erros comuns

Comandos que só existem no pipeline: quando um falha, ninguém consegue repetir em casa. Um passo com "continue on error": fica vermelho e não diz nada. Um job chamado "CI" que faz tudo: o nome não diz o que quebrou. Repetir uma execução vermelha até ficar verde: em vez disso, leia a primeira falha.

## Segurança

O pipeline só usa a senha pública de prática, com um banco que vive alguns minutos. Nunca dê a ele os segredos da loja para "testar melhor". O log dele pode ser lido por todos que veem o repositório.

## Atividade guiada

Em `stockhouse-clean`, faça cada mudança sozinha. Preveja **o primeiro passo que fica vermelho**, ou que nenhum fica. Depois execute os passos e desfaça a mudança com `git restore .`.

1. Alguém acrescentou `unit: Mapped[str | None] = mapped_column(String(20))` em `Product`, em `app/models.py`. A migração também existe, e na máquina dessa pessoa tudo passa. Lá, `git status` mostra `?? migrations/versions/0005_product_unit.py`.
2. `import httpx2` no início de `app/errors.py`, porque o pacote está instalado.
3. A linha `USER` some do `Dockerfile`.
4. Em `list_products`, em `app/catalog.py`, uma primeira linha `__import__("time").sleep(0.5)`.

5. `tools/judge.py` não está no workflow. Meça-o no seu projeto e decida: a cada mudança, antes de uma entrega ou nunca? Escreva o motivo em `docs/testing.md`.

Remova a cópia limpa como antes. Compare com a [resposta](../answers/README.pt-BR.md#o-pipeline-do-projeto). Para um primeiro pipeline, passo a passo, veja [o laboratório de pipeline](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/ci-cd/10-integrated-quality-pipeline-lab/README.pt-BR.md).

## Resumo

Um pipeline é uma lista de provas, na ordem que melhor explica uma falha. Ele executa os comandos que você consegue executar em casa, em uma cópia que só tem o repositório. O que não está na lista não está provado.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Quando migrar](../when-to-migrate/README.pt-BR.md) · [Próxima: Do commit à versão](../from-commit-to-version/README.pt-BR.md)
