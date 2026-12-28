# Fazer as perguntas certas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Transformar as dúvidas de um pedido em perguntas cujas respostas mudam a solução

## Pré-requisitos

[Seu ritmo de trabalho](../../m00/working-rhythm/README.pt-BR.md), e o arquivo `request.md` com a mensagem de Marina separada em fatos, desejos e dúvidas.

## Conceitos

Você tem uma lista de dúvidas, e Marina tem pouco tempo. Enviar tudo é tão ruim quanto não perguntar nada: depois da décima pergunta, as respostas ficam curtas e descuidadas. Então escolha.

Para cada dúvida, imagine duas respostas diferentes. Se elas levam a dois serviços diferentes, pergunte. Se levam ao mesmo, não pergunte: decida e anote o que decidiu.

Depois escreva a pergunta de um jeito que uma pessoa que cuida de uma loja consiga responder:

- **Pergunte sobre o trabalho, não sobre a solução.** Ela sabe o que acontece na loja. Você sabe o que um banco de dados consegue fazer.
- **Pergunte uma coisa de cada vez.** Duas perguntas na mesma frase costumam receber uma resposta só.
- **Não sugira a resposta.** "Você não precisa de X, certo?" recebe um "certo", e você não aprende nada.

## Exemplos

Três dúvidas passam pelo teste das duas respostas:

| Dúvida | Se a resposta for A | Se a resposta for B | Perguntar? |
|---|---|---|---|
| E as caixas entre dois depósitos? | Ela quer ver: uma transferência tem dois passos e um estado novo | Ela não quer: uma transferência é um passo | Sim |
| As planilhas acabam? | Acabam: alguém digita a primeira contagem, uma vez | Continuam: os dois precisam ficar iguais todos os dias | Sim |
| O código de um produto pode ter letras minúsculas? | Pode: uma regra sobre códigos | Não pode: outra regra sobre códigos | Não, decida |

Agora o texto. A primeira dúvida poderia virar "uma transferência deve ser atômica?", e Marina não entenderia. Em vez disso, pergunte: "Quando as caixas saem do Norte, o que você precisa ver até elas chegarem ao Sul?"

## Resultados esperados

Marina responde às duas perguntas em um minuto:

- Caixas: "Não preciso ver a caminho. Basta que saiam de um lado e entrem no outro."
- Planilhas: "Sim, acabam. No primeiro dia contamos tudo e digitamos o resultado."

Cada resposta tirou trabalho: um estado que você não vai construir e uma sincronização que ninguém vai manter. A segunda também trouxe algo novo: a primeira contagem será digitada por uma pessoa, que pode errar. Uma boa resposta muitas vezes abre outro assunto, então deixe espaço para isso.

## Erros comuns

Responder pelo cliente: "ela com certeza quer ver as caixas" custa uma semana quando está errado. Perguntar por uma solução: "você quer um aplicativo?" sempre soa bem, então pergunte o que ela quer decidir com ele. Guardar as respostas só na memória ou em uma conversa: em um mês, ninguém vai saber por que a transferência tem um passo só.

## Segurança

Com um cliente real, peça permissão antes de publicar as respostas. Como uma loja perde produtos e quem pode corrigir os números é informação do negócio, mesmo sem nomes. Aqui tudo é inventado.

## Atividade guiada

Os documentos do seu plano ficam em `my-stockhouse/docs`. Em `my-stockhouse`, crie a pasta com `mkdir docs`. Escreva na sua língua e deixe os nomes do código em inglês.

1. Para cada dúvida de `request.md`, escreva duas respostas possíveis e o que cada uma muda. Tire as perguntas que não mudam nada.
2. Uma pessoa da equipe preparou estas quatro perguntas. Reescreva cada uma: "Você precisa de alta disponibilidade?", "As reservas devem ter TTL?", "Você não precisa de gráficos, certo?" e "Que papéis e permissões você quer?"
3. Crie `docs/requirements.md` com uma tabela de duas colunas, pergunta e resposta, só com as suas perguntas preenchidas. Depois abra a [resposta](../answers/README.pt-BR.md#fazer-as-perguntas-certas), onde Marina responde, e complete a tabela com as palavras dela.

## Resumo

Pergunte só quando duas respostas levam a dois serviços diferentes. Pergunte sobre o trabalho, com as palavras do cliente, e anote a resposta onde toda a equipe consiga achar.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Escrever requisitos](../requirements/README.pt-BR.md)
