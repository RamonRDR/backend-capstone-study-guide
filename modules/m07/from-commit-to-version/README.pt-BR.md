# Do commit à versão

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Ligar a versão, o changelog, a tag e a imagem de uma entrega

## Pré-requisitos

[O pipeline do projeto](../the-project-pipeline/README.pt-BR.md), com tudo em commits. As ferramentas só precisam de Python. O último comando do exemplo precisa do Docker.

## Conceitos

A Marina diz: "desde ontem, o login me recusa". Qual versão está no ar? `GET /health` diz `0.6.0`. Agora você precisa ir desse número ao código, à imagem e ao que contou às pessoas sobre ela. Se cada lugar tem um número próprio, a primeira hora vai embora descobrindo o que está no ar.

Então a versão é escrita em um lugar, `app/__init__.py`, e todos os outros a repetem:

| Lugar | A pergunta que responde |
|---|---|
| `contract.json` | O que foi prometido a quem usa a API? |
| `CHANGELOG.md` | O que mudou para quem usa ou executa o serviço? |
| A tag, `v0.6.0` | Qual é o commit? |
| A imagem, `stockhouse:0.6.0` | O que exatamente roda? |

As pessoas esquecem de repetir, então um programa compara: `tools/version.py`. E uma versão que foi entregue [nunca muda](https://semver.org/): uma correção é um número novo. O custo é um pouco de disciplina antes de cada entrega e alguns números "gastos" em erros pequenos. Números são de graça.

## Exemplos

Traga a ferramenta, o teste dela e o histórico das versões antigas. Em `app/__init__.py`, mude a versão para `0.6.0`. Em `CHANGELOG.md`, apague toda a entrada da 0.6.0, porque você vai escrever a sua. Depois execute a ferramenta:

```bash
cp ../backend-capstone-study-guide/stockhouse/0.6/tools/version.py tools/
cp ../backend-capstone-study-guide/stockhouse/0.6/tests/test_version.py tests/
cp ../backend-capstone-study-guide/stockhouse/0.6/CHANGELOG.md .
python tools/version.py
```

Conserte os dois lugares. O contrato primeiro, porque a comparação diz o que o changelog precisa admitir. Depois escreva a entrada, acima da de 0.5.0:

```bash
python tools/contract.py
python tools/contract.py save
```

```markdown
## 0.6.0, 2026-12-28

- **Whoever runs it must act:** the public practice password is accepted only with
  `STOCKHOUSE_ENVIRONMENT=practice`. Without that word, the service stops at startup.
- No operation of the API changed.
```

Execute `python tools/version.py` de novo e faça o commit. Agora construa a imagem e dê a ela também o commit. Funciona no Bash e no PowerShell:

```bash
docker build --tag stockhouse:0.6.0 --label "org.opencontainers.image.revision=$(git rev-parse HEAD)" .
docker inspect stockhouse:0.6.0 --format "{{json .Config.Labels}}"
```

## Resultados esperados

A primeira execução da ferramenta, a comparação do contrato, a segunda execução e o rótulo, no Linux:

```text
app/__init__.py says 0.6.0, and contract.json says 0.5.0
app/__init__.py says 0.6.0, and the first entry of CHANGELOG.md says 0.5.0

0 breaking change(s).

0.6.0

{"org.opencontainers.image.revision":"e0b8b7c579c917c24b4c482fc510904d40334d51"}
```

A partir de uma imagem no ar, agora você chega ao commit sem perguntar a ninguém.

## Erros comuns

Copiar a lista de commits para o changelog: "refactor settings" não diz nada à Marina. Esconder no meio da lista o que obriga alguém a agir: isso vai primeiro. Chamar a imagem de `latest`: amanhã o mesmo nome é outra coisa. "The suite must pass before it can be judged": o seu `judge.py` antigo não copia `CHANGELOG.md`, que um teste agora lê. Traga o novo.

## Segurança

O changelog é público se o repositório for. Diga que uma fraqueza foi corrigida e o que fazer, sem dar a receita para quem ainda não atualizou. O workflow da release só recebe permissão de escrita no job que publica, e em nenhum outro lugar.

## Atividade guiada

1. Traga o resto: copie `tools/judge.py`, `app/main.py`, que só muda a primeira linha, e os dois arquivos de `.github/workflows`. Em `tools/defects.json`, acrescente os dois defeitos novos do marco depois dos seus: "two versions migrate at the same time" e "the shop accepts the public password".
2. Leia `release.yml`. Preveja o que `python tools/version.py` responde com cada um destes nomes e quais releases parariam: `v0.6.0`, `0.6.0`, `v0.6`, `v0.5.0`. Depois execute.
3. Complete a sua entrada. Para cada fato, decida se ele entra e escreva com as palavras de quem lê: o serviço roda a partir de uma imagem sem root; o endereço pode vir de um arquivo; o seed recusa a loja; um bloqueio em `env.py`; o pipeline existe; um teste mudou de nome.
4. Uma hora depois de uma release, você acha um erro nela. Alguém propõe: "apague a tag, corrija e crie a mesma tag de novo; ninguém viu". Responda.

Não crie a tag ainda: duas aulas ainda testam esta versão. Compare com a [resposta](../answers/README.pt-BR.md#do-commit-à-versão). Para as ferramentas de uma release, veja [gestão de releases](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/professional-workflows/12-release-management/README.pt-BR.md).

## Resumo

Um número, escrito uma vez e repetido pelo contrato, pelo changelog, pela tag e pela imagem. Um programa recusa a entrega quando eles discordam, e o que foi entregue nunca muda.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: O pipeline do projeto](../the-project-pipeline/README.pt-BR.md) · [Próxima: Voltar uma versão](../going-back/README.pt-BR.md)
