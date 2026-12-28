# Escopo e o que fica fora

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Decidir o que a primeira versão deixa de fora e registrar o motivo

## Pré-requisitos

[Critérios de aceite](../acceptance-criteria/README.pt-BR.md).

## Conceitos

A lista de requisitos diz o que a versão 1.0 faz. Ela não diz o que aconteceu com o aplicativo de gráficos, e Marina vai perguntar em primeiro de março. Se ninguém escreveu, ela vai lembrar que pediu, e você vai lembrar que era um "seria legal". As duas lembranças estão certas.

O **escopo** é o que entra em uma versão. Um **item fora do escopo** é algo razoável que você decidiu deixar de fora. Escreva três coisas sobre ele:

- **O que** fica fora, com as palavras do cliente.
- **Por quê**, com um fato ou uma resposta, não com "sem tempo".
- **Quando olhar de novo**, com um sinal que alguém consiga perceber. "Depois" não é um sinal.

Para decidir, faça duas perguntas. Que requisito falha sem isso? O que a loja faz em primeiro de março se isso não existir? Se nenhum requisito falha e a loja tem um jeito aceitável, pode esperar. O custo é real: alguém vai fazer à mão o que o serviço não faz, e dizer não exige uma conversa.

## Exemplos

A frase 7 diz "seria legal ter um aplicativo com gráficos". A resposta de Marina foi que ela quer decidir o que comprar, e que uma lista já serve. Nenhum requisito falha, porque o R2 já dá as quantidades. Então a linha é:

| O que | Por quê | Quando olhar de novo |
|---|---|---|
| Aplicativo e gráficos | A decisão por trás deles é o que comprar, e uma lista responde | Depois do primeiro mês de uso |

E é assim que você conta a ela: "A versão 1.0 não tem aplicativo nem gráficos. Você terá uma lista com a quantidade de cada produto em cada depósito, para decidir o que comprar. Depois de um mês de uso, a gente revê a lista e vê o que falta."

## Resultados esperados

Marina pode aceitar ou pode dizer que a lista não basta. Os dois são bons resultados na primeira semana, e só o primeiro é bom na última. Note que a mensagem começa pelo que fica fora, sem esconder no fim, e que oferece o que o cliente precisa, não um pedido de desculpas.

## Erros comuns

Listar coisas absurdas, como "sem inteligência artificial": um item fora do escopo é algo que alguém poderia esperar. Construir uma parte "para facilitar depois": meio aplicativo é trabalho hoje e um palpite sobre amanhã. Deixar de fora algo de que um requisito precisa: sem o histórico, o R7 falha, então isso não é uma escolha de escopo.

## Segurança

Proteção não é um extra para cortar em silêncio. Se uma versão sai sem login, o plano precisa dizer quem consegue acessar o serviço, e o cliente precisa saber. Neste projeto, o login entra antes do 1.0 porque o R6 precisa dele.

## Atividade guiada

1. Em `docs/requirements.md`, crie a seção "Fora da versão 1.0" com a linha dos gráficos. Acrescente uma linha para cada um destes, com motivos tirados da mensagem e das respostas de Marina: caixas "a caminho"; liberação automática de produtos separados; preços, clientes e notas fiscais; "nunca falhe".
2. Uma pessoa da equipe propõe três acréscimos: um terceiro depósito, um e-mail quando um produto está acabando e uma foto de cada produto. Para cada um, decida: já cabe, fica fora ou precisa de uma pergunta a Marina.
3. Escreva a Marina, em no máximo quatro frases, que os produtos separados não serão liberados automaticamente.

Compare com a [resposta](../answers/README.pt-BR.md#escopo-e-o-que-fica-fora).

## Resumo

O que fica fora é uma decisão como qualquer outra: o quê, por quê e que sinal faz você olhar de novo. Conte ao cliente cedo, quando a resposta ainda pode mudar o plano.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Critérios de aceite](../acceptance-criteria/README.pt-BR.md) · [Próxima: Riscos e incertezas](../risks-and-unknowns/README.pt-BR.md)
