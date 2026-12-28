# Seu ritmo de trabalho

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Trabalhar em passos pequenos, com branch, teste, commit e uma nota de cada decisão

## Pré-requisitos

[Executar o primeiro marco](../running-the-first-milestone/README.pt-BR.md), com a sua mudança desfeita e os nove testes passando. Se o Git ainda não sabe o seu nome, veja [o primeiro commit](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/getting-started/05-first-commit/README.pt-BR.md).

## Conceitos

Um projeto longo raramente falha em um dia ruim. Ele falha quando, depois de duas semanas, ninguém sabe qual dos 40 arquivos mudados quebrou o serviço, ou por que uma linha estranha existe. Um ciclo pequeno e sem graça evita as duas coisas:

1. Diga em uma frase o que vai ficar diferente.
2. Crie uma branch.
3. Escreva um teste e veja ele falhar pelo motivo que você espera.
4. Faça a menor mudança que faz o teste passar e execute todos os testes.
5. Se você escolheu entre dois caminhos, escreva uma nota. Depois faça o commit.

Se a frase do passo 1 precisa de um "e", provavelmente são dois ciclos. A nota é para a pessoa que vai perguntar "por quê?" daqui a três meses, e pode ser você. Três linhas bastam: o que você decidiu, a outra opção e o motivo. O M02 mostra um formato mais completo para as decisões grandes.

## Exemplos

Primeiro, transforme `my-stockhouse` em um repositório. Crie um arquivo chamado `.gitignore` com o que deve ficar fora dele:

```text
.venv/
__pycache__/
.pytest_cache/
```

```bash
git init -b main
git add .
git status --short
git commit -m "chore: start from Stockhouse 0.1"
```

Agora um ciclo de verdade. Alguém copiou o endereço com um espaço no fim. O serviço iniciou, mas nunca ficou pronto, porque o PostgreSQL procurou um banco cujo nome termina com um espaço. Em uma frase: espaços em volta do endereço são ignorados.

```bash
git switch -c trim-the-address
```

Acrescente o teste no fim de `tests/test_settings.py` e execute antes de mudar o serviço:

```python
def test_spaces_around_the_address_are_ignored():
    url = "postgresql+psycopg://ana:secret@localhost/stock"
    assert load_settings({DATABASE_URL: f" {url}\n"}) == Settings(url)
```

```bash
python -m pytest -q tests/test_settings.py
```

Depois mude uma linha em `app/settings.py` e execute todos os testes:

```python
    url = environment.get(DATABASE_URL, "").strip()
```

Houve uma escolha, então crie `DECISIONS.md` com uma nota:

```markdown
## Spaces around the database address are ignored

- Other option: refuse the address with an error.
- Reason: a space at the end is invisible, and it is never part of a valid address.
```

```bash
git add .
git commit -m "fix: ignore spaces around the database address"
git switch main
git merge trim-the-address
```

## Resultados esperados

`git status --short` deve mostrar 14 arquivos e nada de `.venv`. O teste falha primeiro, e o motivo é o espaço do início:

```text
E           RuntimeError: STOCKHOUSE_DATABASE_URL must be set and start with postgresql+psycopg://
1 failed, 5 passed in 0.03s
```

Depois da mudança, tudo passa:

```text
10 passed in 0.16s
```

A sua versão agora é diferente do marco 0.1 do guia, e tudo bem. O verificador continua aceitando, porque o contrato não mudou.

## Erros comuns

Escrever o teste depois da mudança e nunca ver ele falhar: um teste que não consegue falhar também passa. Um commit chamado "mudanças" no fim do dia: não dá para desfazer metade dele. Uma nota que diz o que o código já diz: escreva o motivo e a opção que você recusou.

## Segurança

Leia o `git status` antes de cada commit, principalmente do primeiro. Uma senha que entra no histórico continua lá mesmo depois de você apagar o arquivo. O endereço deste guia é público e fictício, mas crie o hábito com ele.

## Atividade guiada

1. Apague as palavras `and start with {PREFIX}` da mensagem de erro em `app/settings.py` e execute os testes. O que o resultado diz a você?
2. Faça um ciclo completo: uma branch, um teste que falha enquanto as palavras faltam, a mensagem de volta, todos os testes passando e um commit.
3. Alguém planeja um commit só: "criar a tabela de produtos, renomear uma variável, corrigir a verificação de saúde e atualizar o README". Divida em ciclos e diga qual precisa de uma nota.

Compare com a [resposta](../answers/README.pt-BR.md#seu-ritmo-de-trabalho).

## Resumo

Uma frase, uma branch, um teste que falha primeiro, uma mudança pequena, um commit, e uma nota quando houve uma escolha. O seu repositório está pronto para o próximo módulo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Executar o primeiro marco](../running-the-first-milestone/README.pt-BR.md)
