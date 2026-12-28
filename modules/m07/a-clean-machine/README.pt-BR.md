# Prova em uma máquina limpa

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Seguir as suas próprias instruções em uma pasta vazia e corrigir cada passo que falta

## Pré-requisitos

[Voltar uma versão](../going-back/README.pt-BR.md), com o banco de volta na 0004, `0005_lab.py` apagado e tudo em commits. O Docker é opcional aqui: escolha o caminho que o README do seu projeto vai prometer.

## Conceitos

"Na minha máquina funciona" é verdade, e esse é o problema. Durante sete módulos, a sua máquina recebeu variáveis, pacotes, um banco com dados e pequenos consertos de que você já não lembra. Cada um pode esconder um passo que falta nas suas instruções:

| O que esconde | Como tirar |
|---|---|
| Arquivos que nunca entraram em um commit | Um clone, não uma cópia da pasta |
| Variáveis do terminal | Um terminal novo |
| O ambiente ativo, com os pacotes dele | Um `.venv` novo, ou só a imagem |
| Tabelas e pessoas que já existem | Um banco vazio |
| O que você sabe | Fazer só o que está escrito |

O último é o mais difícil. Quando a sua mão fizer algo que a página não diz, pare: esse é o achado. Uma segunda máquina de verdade, ou outra pessoa, é uma prova mais forte. Esta custa dez minutos, e você pode repeti-la antes de cada entrega.

## Exemplos

Este é um primeiro `README.md`, curto e errado de um jeito normal:

```markdown
# Stockhouse

The stock of a company with more than one warehouse. Lumen Supplies and its people are invented.

    docker compose up --build --detach --wait

Open http://127.0.0.1:8000/docs and log in as marina, with the password practice-only.
```

Ele entrou em um commit e foi seguido em um terminal novo, em um clone. O projeto ganhou um nome próprio em um `.env`, como em [Tudo com um comando](../everything-with-one-command/README.pt-BR.md):

```text
COMPOSE_PROJECT_NAME=stockhouse-clean
STOCKHOUSE_VERSION=clean
```

## Resultados esperados

Tudo iniciou, e então o login recusou. Isto foi executado no Linux com Docker, e o `call.py` fez a requisição:

```text
 Container stockhouse-clean-api-1 Healthy
401 {"type":"/problems/not-authenticated","title":"Log in first","status":401,"detail":"The user or the password is wrong."}
```

O passo que falta é `docker compose run --rm api python -m app.seed`. Na máquina de quem escreveu, a marina existia desde o M05, então a página parecia certa. Sem o nome no `.env`, o clone teria usado o mesmo volume de `my-stockhouse`, com a marina incluída, e o teste teria passado. Uma cópia limpa com um banco antigo não é limpa.

## Erros comuns

Copiar a pasta em vez de clonar: os arquivos sem commit vêm junto. Consertar o clone: o conserto some com ele, então escreva no projeto e clone de novo. Escrever "configure o ambiente": um passo diz o que digitar e o que aparece. Testar só até a primeira tela: vá até a primeira resposta útil.

## Segurança

O README tem a senha pública de propósito. Diga ao lado que ela é para a prática e que as portas só estão abertas para esta máquina. Antes de cada `down --volumes`, leia em que pasta você está: a cópia limpa e o seu projeto têm o mesmo comando.

## Atividade guiada

1. Escreva o seu `README.md`: o que é em duas frases, o que precisa estar instalado, como iniciar, como ver a primeira resposta útil, como executar os testes e como parar. Escreva de memória e faça o commit.
2. Pare o seu serviço, para liberar a porta 8000, e também o seu banco, se você usa o Docker: `docker compose stop`. Abra um **terminal novo** na pasta de cima:

```bash
git clone my-stockhouse stockhouse-clean
cd stockhouse-clean
```

Com o Docker, crie o `.env` do exemplo. Sem ele, crie um banco vazio como administrador, com `CREATE DATABASE stockhouse_clean OWNER stockhouse;`, e use o nome dele no endereço.

3. Siga só o que está escrito. Para cada parada, preencha uma linha: passo, o que eu esperava, o que aconteceu, o que faltava. Corrija o README em `my-stockhouse`, faça o commit, apague o clone com o banco dele e recomece até não haver parada.
4. Com a cópia limpa no ar e os dados de exemplo dela carregados, confira o marco por fora. Depois remova a cópia e, em `my-stockhouse`, com o seu próprio banco iniciado, execute o resto. O verificador registra um produto chamado `CHECK-` e um código aleatório a cada vez:

```bash
python ../backend-capstone-study-guide/practice/check.py 0.6
```

```bash
python -m pytest -q
python tools/judge.py
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.6/app app
```

5. Atualize a tabela de `docs/testing.md` com o que este módulo prova. Se tudo estiver verde, crie a tag. Publicá-la é escolha sua, e nada aqui precisa disso:

```bash
python tools/version.py v0.6.0
git tag -a v0.6.0 -m "Stockhouse 0.6.0"
```

Compare com a [resposta](../answers/README.pt-BR.md#prova-em-uma-máquina-limpa).

## Resumo

Instruções são código que roda em uma pessoa, e também precisam de teste. Um clone, um terminal novo e um banco vazio mostram o que a sua máquina estava escondendo. O seu Stockhouse está agora no marco 0.6.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Voltar uma versão](../going-back/README.pt-BR.md)
