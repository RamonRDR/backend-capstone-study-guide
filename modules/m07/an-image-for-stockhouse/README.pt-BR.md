# Uma imagem para o Stockhouse

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Construir uma imagem pequena que roda sem root e contém só o que o serviço precisa

## Pré-requisitos

[Avaliar a suíte](../../m06/judging-the-suite/README.pt-BR.md), com o marco 0.5 em `my-stockhouse` e tudo em commits. Este módulo usa o Docker com o Compose nas partes de container. Sem o Docker, leia as saídas mostradas e faça as partes que rodam com Python: cada aula diz quais são, e a última pode ser concluída dos dois jeitos.

## Conceitos

O Stockhouse funciona na sua máquina. Essa máquina tem o Python certo, os pacotes dos testes, as suas anotações e talvez um arquivo com uma senha. Ninguém sabe de quais dessas coisas o serviço precisa de verdade, até ele rodar sem elas.

Uma imagem obriga a responder. Ela só tem o que você colocou nela, e a mesma imagem pode então rodar em qualquer lugar. Estas são as decisões deste projeto:

| Decisão | Motivo | Custo |
|---|---|---|
| A base é fixada pelo digest, e os pacotes pelos hashes | Duas construções partem das mesmas peças | Alguém precisa atualizá-los de propósito |
| Os pacotes entram antes do código | Mudam menos, então a camada deles é reaproveitada | Nenhum |
| O serviço roda como o usuário 10001 | Um defeito nele não tem os poderes do root | Ele não consegue escrever na própria pasta |
| `.dockerignore` recusa tudo e depois lista o que pode entrar | Um arquivo que alguém criar amanhã fica de fora | Uma pasta nova do serviço precisa entrar na lista |

## Exemplos

Primeiro, dê um nome ao estado de hoje. A aula [Voltar uma versão](../going-back/README.pt-BR.md) volta a ele:

```bash
git tag v0.5.0
cp ../backend-capstone-study-guide/stockhouse/0.6/.dockerignore .
cp ../backend-capstone-study-guide/stockhouse/0.6/Dockerfile .
```

Abra os dois arquivos. No `Dockerfile`, esta é a parte com as decisões:

```text
COPY requirements/runtime.txt requirements/
RUN pip install --no-cache-dir --require-hashes --only-binary :all: -r requirements/runtime.txt

COPY alembic.ini ./
COPY migrations migrations
COPY app app

USER 10001:10001
```

A lista é `runtime.txt`, e não `dev.txt`: o pytest fica de fora. Crie um arquivo `.env` com uma linha inventada, `PASSWORD=invented`, como alguém poderia fazer um dia. Depois construa e olhe dentro:

```bash
docker build --tag stockhouse:0.5.0 .
docker image ls stockhouse:0.5.0
docker run --rm stockhouse:0.5.0 id -u
docker run --rm stockhouse:0.5.0 ls -A
docker run --rm stockhouse:0.5.0
```

## Resultados esperados

Executado no Linux com Docker. O tamanho varia com a plataforma, e a última saída está encurtada:

```text
IMAGE              ID             DISK USAGE   CONTENT SIZE
stockhouse:0.5.0   4278dcb3bffe        261MB         62.6MB

10001

alembic.ini
app
migrations
requirements

RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
```

Nenhum `.env`, nenhum `.git`, nenhum teste e nenhum `call.py`. O último comando não é uma falha da imagem: ela não leva endereço de propósito, então se recusa a iniciar, como o serviço fazia no M00.

## Erros comuns

Instalar o `dev.txt` "porque os testes precisam": a loja não executa testes. Escrever o endereço no `Dockerfile` com `ENV`: quem tem a imagem tem a senha. Apagar um segredo em uma linha seguinte: a camada anterior ainda o tem. "Nada funciona depois que criei uma pasta": ela não está no `.dockerignore` ou não tem `COPY`.

## Segurança

Olhe dentro de uma imagem antes de entregá-la a alguém, porque não dá para pegá-la de volta. Não ser root reduz o estrago de um defeito, mas não remove o defeito. Uma base fixada também fica com os problemas conhecidos até alguém atualizá-la.

## Atividade guiada

Faça cada mudança sozinha, preveja antes de construir e desfaça. Use a tag `stockhouse:lab`. Sem o Docker, escreva as previsões e compare.

1. Uma pessoa da equipe troca as três últimas linhas `COPY` por `COPY . .`, "para ninguém esquecer uma pasta". O que `ls -A` mostra? E se o `.dockerignore` também for movido para fora da pasta?
2. Mova as três linhas `COPY` para cima da instalação dos pacotes e construa. Acrescente um comentário em `app/rules.py` e construa de novo. Quais camadas são reaproveitadas? Compare com a ordem original.
3. Alguém pede `python:3.13-slim`, sem o digest, "para receber as correções sozinho". O que você ganha e o que perde?

No fim, apague o `.env`, execute `docker image rm stockhouse:lab` e faça o commit dos dois arquivos. Guarde a imagem `stockhouse:0.5.0`. Compare com a [resposta](../answers/README.pt-BR.md#uma-imagem-para-o-stockhouse).

## Resumo

A imagem é a lista do que o serviço precisa, e nada mais. Fixe o que entra, ordene pela frequência com que muda, recuse tudo o que não está na lista e prove olhando dentro.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Tudo com um comando](../everything-with-one-command/README.pt-BR.md)
