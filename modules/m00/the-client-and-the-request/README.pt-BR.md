# O cliente e o pedido

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Ler o pedido de uma empresa fictícia e separar fatos, desejos e dúvidas

## Pré-requisitos

[Conferir se você está pronto](../readiness-check/README.pt-BR.md).

## Conceitos

Clientes raramente enviam uma lista de requisitos. Eles contam uma história, com problemas, ideias e pressa na mesma mensagem. Se você começa a programar a partir da história, constrói a sua interpretação dela. Então primeiro separe o que recebeu em três grupos:

- **Fato:** algo que acontece ou aconteceu, e que alguém poderia mostrar a você.
- **Desejo:** o que o cliente quer que seja diferente. Pode ser essencial ou só um extra.
- **Dúvida:** o que você ainda não consegue construir, porque a mensagem permite duas leituras diferentes.

Uma frase pode ir para mais de um grupo. Não resolva as dúvidas agora e não as esconda. Uma dúvida anotada custa uma pergunta. Uma dúvida que você respondeu por conta própria, em silêncio, custa refazer o trabalho.

## Exemplos

O cliente deste guia é a Lumen Supplies, uma empresa fictícia que vende produtos elétricos. A gerente, Marina, enviou esta mensagem:

1. "Vendemos lâmpadas, cabos e interruptores, e guardamos tudo em dois depósitos, Norte e Sul."
2. "Hoje cada depósito tem a própria planilha."
3. "No mês passado vendemos 12 lâmpadas que não tínhamos. Dois vendedores olharam o mesmo número ao mesmo tempo."
4. "Às vezes caixas vão de um depósito para o outro, e por algumas horas ninguém sabe onde elas estão."
5. "Quando um cliente precisa de tempo para decidir, separamos os produtos."
6. "Só algumas pessoas deveriam poder corrigir os números, e quero saber quem corrigiu."
7. "Seria legal ter um aplicativo com gráficos."
8. "Preciso de um sistema moderno que nunca falhe, o mais rápido possível."

## Resultados esperados

Estas são as três primeiras frases, separadas:

| Frase | Fato | Desejo | Dúvida |
|---|---|---|---|
| 1 | Três tipos de produto, dois depósitos | Nenhum | Pode abrir um terceiro depósito? |
| 2 | Duas planilhas separadas | Um lugar só para os dois, mas ela não disse isso | As planilhas acabam ou continuam junto com o sistema? |
| 3 | 12 lâmpadas vendidas sem estoque, com a causa | Nunca vender o que não existe | O que o segundo vendedor deve ver? |

A frase 3 é a mais valiosa: tem um número, uma causa e um prejuízo. A palavra "moderno", da frase 8, não tem nada disso.

## Erros comuns

Transformar um desejo em fato: "eles precisam de um aplicativo" é a sua conclusão, não o que acontece hoje. Jogar fora uma frase vaga: "nunca falhe" esconde uma preocupação real, e uma pergunta pode achá-la. Escrever dúvidas técnicas para o cliente: Marina sabe dizer por quanto tempo os produtos ficam separados, mas não que índice criar.

## Segurança

Pedidos reais trazem nomes, preços e reclamações reais. Deixe isso fora de um repositório público. Aqui a empresa, Marina e os números são inventados, então você pode publicar as suas anotações.

## Atividade guiada

Copie a mensagem para um arquivo chamado `request.md`. Embaixo, faça a mesma tabela para as frases 4 a 8. Escreva cada dúvida como uma pergunta que Marina consiga responder sem saber programar. Marque as duas dúvidas que mais mudariam o projeto.

Compare com a [resposta](../answers/README.pt-BR.md#o-cliente-e-o-pedido). As suas dúvidas podem ser diferentes e também boas.

## Resumo

Antes de planejar, separe a mensagem em fatos, desejos e dúvidas. Guarde as palavras do cliente e escreva cada dúvida como uma pergunta. O próximo módulo transforma isso em requisitos.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Conferir se você está pronto](../readiness-check/README.pt-BR.md) · [Próxima: O projeto Stockhouse](../the-stockhouse-project/README.pt-BR.md)
