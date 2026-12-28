# Fechar a versão 1.0.0

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Comparar a entrega com o primeiro plano e dizer o que falta, com os motivos

## Pré-requisitos

[Revisão com rubrica](../review-with-a-rubric/README.pt-BR.md), com as pequenas mudanças da revisão feitas e em commits.

## Conceitos

Um projeto sem fim fica "quase pronto" por meses. Fechá-lo é uma decisão, e ela tem três partes: comparar o que foi pedido com o que foi entregue, dizer o que falta e fixar a versão.

A comparação usa a lista de [Escrever requisitos](../../m01/requirements/README.pt-BR.md), linha por linha, e um "sim" precisa de uma prova que alguém consiga executar. "Em parte" é uma boa resposta quando é verdade.

O que falta recebe três colunas: quem sente a falta, por que falta e antes de que precisa existir. "Trabalhos futuros" não tem nenhuma delas, então esconde o problema.

O número 1.0.0 não quer dizer "perfeito". No [versionamento semântico](https://semver.org/), antes dele tudo pode mudar, e ele define a API pública. De agora em diante, um cliente pode confiar no contrato, e uma mudança que quebra vai para `/v2`. Essa promessa é o custo do número.

## Exemplos

Três linhas da comparação, como ficam para o Stockhouse deste guia:

| ID | Pedido | Entregue | Prova |
|---|---|---|---|
| R3 | Nunca deixar um saldo abaixo de zero | Sim | `test_rules.py`, `test_stock.py` |
| Q1 | 20 retiradas ao mesmo tempo, 5 unidades, exatamente 5 dão certo | Sim | `test_simultaneous.py` |
| Q3 | Uma pessoa nova inicia o serviço em 15 minutos | Em parte | Quem escreveu seguiu o README em uma cópia limpa. Ninguém novo tentou |

Agora a versão. Em `app/__init__.py`, escreva `1.0.0`. Mude a primeira linha de `app/main.py`, copie o arquivo do Compose cujo exemplo ainda cita a 0.6 e pergunte às ferramentas o que não concorda:

```python
"""Stockhouse 1.0: the stock of Lumen Supplies, with logs that follow each request."""
```

```bash
cp ../backend-capstone-study-guide/stockhouse/1.0/compose.shop.yaml .
python tools/version.py
python tools/contract.py
```

## Resultados esperados

Executado no Linux com PostgreSQL 17 no Docker:

```text
app/__init__.py says 1.0.0, and contract.json says 0.6.0
app/__init__.py says 1.0.0, and the first entry of CHANGELOG.md says 0.6.0
0 breaking change(s).
```

Nenhuma operação mudou desde a 0.6, então `python tools/contract.py save` é seguro, e `git diff contract.json` mostra uma linha:

```diff
-    "version": "0.6.0"
+    "version": "1.0.0"
```

Isso também mostra um limite. `X-Request-ID` é novo, clientes podem começar a depender dele, e esse arquivo não o conhece. A promessa dele vive só no texto de `docs/api.md` e em um teste.

## Erros comuns

Acrescentar "só mais uma coisa" durante o fechamento: ela entra sem revisão, no pior dia. Apagar o primeiro plano para que fique igual ao resultado: as diferenças são o que você aprendeu. Escrever "sim" ao lado de um requisito que ninguém testou. Corrigir algo na 1.0.0 depois da entrega: a correção é a 1.0.1.

## Segurança

A 1.0.0 não é permissão para abrir o serviço em uma rede. Não há HTTPS nem limite de logins errados, e os dois precisam existir antes de outra máquina se conectar. Escreva isso onde o cliente lê, e não só em `docs/security.md`.

## Atividade guiada

1. Escreva `docs/closing.md` a partir dos seus `docs/requirements.md` e `docs/plan.md`, com quatro partes: cada requisito com a sua prova, o que mudou do primeiro plano e por quê, o que falta e o que você faria de outro jeito.
2. Escreva a entrada da 1.0.0 em `CHANGELOG.md`, como a primeira, com o título no formato das outras. Decida o que entra perguntando quem lê: alguém que usa o serviço ou cuida dele. Atualize `docs/api.md`, `docs/security.md`, `docs/testing.md` e a tabela de volta em `docs/delivery.md`.
3. Reinicie o serviço, com o banco migrado e os dados de exemplo, e execute as verificações finais. O verificador registra um produto `CHECK-` a cada vez:

```bash
python tools/version.py v1.0.0
python -m pytest -q
python tools/judge.py
python ../backend-capstone-study-guide/practice/check.py 1.0
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/1.0/app app
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/1.0/tests tests
```

4. Faça o commit. A tag `v1.0.0`, um repositório público e uma imagem publicada são escolha sua, como em [Do commit à versão](../../m07/from-commit-to-version/README.pt-BR.md), e o projeto está completo sem eles. Depois encontre a frase que você escreveu em [O que é um capstone](../../m00/what-is-a-capstone/README.pt-BR.md), sobre o que o seu projeto deveria provar. Ele prova? Escreva a resposta em três frases: o que ele prova, como alguém pode conferir e o que ele não prova.

Compare com a [resposta](../answers/README.pt-BR.md#fechar-a-versão-100).

## Resumo

Fechar é comparar, admitir e fixar o número. Cada requisito tem uma prova ou um "em parte" honesto, cada item que falta tem um momento, e 1.0.0 é uma promessa sobre o contrato. O seu Stockhouse agora está na 1.0.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Revisão com rubrica](../review-with-a-rubric/README.pt-BR.md)
