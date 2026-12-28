# Registros de decisões

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Registrar uma decisão com contexto, alternativas e consequências em uma página

## Pré-requisitos

[Escolher entre alternativas](../choosing-between-options/README.pt-BR.md), com a comparação do saldo à mão, e o `DECISIONS.md` que você escreveu no M00.

## Conceitos

O código mostra o que você fez. Ele nunca mostra o que você recusou, nem por quê. Daqui a seis meses, alguém vai perguntar "por que o saldo está guardado duas vezes?" e pode apagar um deles para limpar. Um registro de decisão responde antes da pergunta.

É uma página, em `docs/decisions/`, com um número que nunca é usado de novo e cinco partes:

- **Estado:** proposta, aceita ou substituída, com a data.
- **Contexto:** o que era verdade naquele dia e obrigou a escolher.
- **Alternativas:** as reais, cada uma com o lado bom e o lado ruim.
- **Decisão:** a escolhida, em uma ou duas frases.
- **Consequências:** o que fica mais fácil, o que fica mais difícil e quando olhar de novo.

Uma página aceita não é reescrita quando você muda de ideia. Você escreve uma página nova, com o próximo número, que diz qual ela substitui. Na antiga, só o estado muda. Assim o histórico dos motivos continua lá, como o histórico de um saldo.

Nem toda escolha merece uma página. Use uma quando a escolha é cara de desfazer ou quando quem lê perguntaria "por quê?". Para as pequenas, as três linhas do M00 bastam.

## Exemplos

Crie a pasta e mova a sua nota curta para ela. Estes comandos funcionam no Bash e no PowerShell:

```bash
mkdir docs/decisions
git mv DECISIONS.md docs/decisions/README.md
```

O `README.md` vira o índice. Escreva a lista de páginas no começo e deixe a nota abaixo dela. Se quiser, transforme cada nome de arquivo em um link:

```markdown
# Decisions

One page each, never deleted. When a decision changes, the new page says which one it replaces.

- 0001-one-direction-between-layers.md: Dependencies go in one direction

# Small choices

## Spaces around the database address are ignored

- Other option: refuse the address with an error.
- Reason: a space at the end is invisible, and it is never part of a valid address.
```

Agora a primeira página, `0001-one-direction-between-layers.md`, sobre a regra que você já testa. Preencha este formulário na língua da sua equipe:

```markdown
# 0001. Dependencies go in one direction

**Status:** accepted, 2026-12-28

## Context

## Options

## Decision

## Consequences
```

## Resultados esperados

Isto é o que diz a página pronta do guia:

| Parte | Conteúdo |
|---|---|
| Contexto | Os arquivos são pequenos e vão crescer. Se todos podem importar todos, uma mudança do banco chega às rotas |
| Alternativas | Um arquivo para tudo: rápido hoje, difícil de testar depois. Pastas por recurso: bom para muita gente, demais para uma pessoa. Arquivos por responsabilidade, com uma regra |
| Decisão | A terceira, com a regra de cada arquivo |
| Consequências | Um teste falha quando um import quebra a regra. Um recurso simples mexe em dois ou três arquivos. Se um arquivo passar de umas 300 linhas, olhar de novo a segunda alternativa |

A última frase é a mais útil para o futuro: ela diz o que tornaria esta decisão errada.

## Erros comuns

Escrever a página semanas depois: você lembra a vencedora e esquece os motivos. Listar só vantagens: uma decisão sem preço não foi uma decisão. Escrever dez páginas em um dia, sobre nomes de variáveis: ninguém vai ler a que importa.

## Segurança

As páginas entram no repositório, e talvez o repositório se torne público. Escreva o motivo, mas não senhas, endereços internos ou fraquezas conhecidas que continuam abertas. Escreva sobre a escolha, e não sobre a pessoa que discordou.

## Atividade guiada

1. Escreva `0002-balance-beside-its-history.md` a partir da comparação da última aula e acrescente ao índice. Não abra a página do guia antes de terminar.
2. Imagine que um ano passou. Três pessoas trabalham no Stockhouse, `main.py` tem 700 linhas e vocês decidem usar uma pasta para cada recurso. A última página é a 0008. Que arquivos você cria ou muda, e o que muda em cada um? Só descreva, sem fazer.

Faça o commit das páginas e compare com a [resposta](../answers/README.pt-BR.md#registros-de-decisões).

## Resumo

Uma página para cada escolha cara: contexto, alternativas, decisão e preço. Uma página antiga é substituída, nunca reescrita.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Escolher entre alternativas](../choosing-between-options/README.pt-BR.md) · [Próxima: Recursos e operações](../resources-and-operations/README.pt-BR.md)
