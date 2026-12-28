# Estimar e replanejar

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Estimar em faixas, comparar com o tempo real e mudar o plano sem esconder

## Pré-requisitos

[Issues e marcos](../issues-and-milestones/README.pt-BR.md), com os riscos e as fatias em `docs/plan.md`.

## Conceitos

Marina pergunta: "fica pronto em primeiro de março?" Você não sabe, e ela ainda precisa de uma resposta. "Dez horas" parece certo e quase sempre está errado. Uma **faixa** é mais honesta: "de 6 a 12 horas" diz quanto você sabe e quanto não sabe.

- O número menor é o tempo se nada der errado.
- O número maior é o tempo se acontecer um dos problemas que você já consegue imaginar. Não é o pior caso de todos.
- Quando o número maior é muito maior que o menor, por exemplo quatro vezes, você ainda não entende o trabalho. Divida ou faça um experimento.

Conte horas de trabalho, não dias, e conte testes, leitura e correções, não só digitação. Quando uma fatia terminar, escreva o tempo real **ao lado** da primeira estimativa. Nunca apague o número antigo, porque é a diferença que ensina você a estimar a próxima.

Quando o trabalho não cabe mais, algo precisa mudar. A data é de Marina: a temporada de mais movimento não espera. A qualidade protege a loja das 12 lâmpadas. Sobra o escopo, e ela decide com você o que sai. Cortar em silêncio, ou pular testes sem contar, só leva o problema para o dia 2 de março.

## Exemplos

Este é um plano depois de duas fatias, em horas. Os números são um exemplo, não uma medição:

| Fatia | Primeira estimativa | Real | O que aprendemos |
|---:|---|---:|---|
| 1 | 3 a 6 | 5 | Preparar o PostgreSQL levou mais tempo que o código |
| 2 | 6 a 12 | 14 | O índice e a conferência do histórico não estavam na estimativa |
| 3 | 6 a 10 | | Mudou para 8 a 14 depois da fatia 2 |

## Resultados esperados

A fatia 1 ficou dentro da faixa. A fatia 2 passou do topo em 2 horas, e o motivo está escrito: havia trabalho fora da lista. Isso é mais útil que "eu demoro demais". A faixa nova da fatia 3 vem desse motivo, não do medo, e a primeira estimativa dela continua visível.

Duas fatias são pouca evidência. Bastam para duvidar das outras faixas, e não bastam para calcular uma correção exata.

## Erros comuns

Dar o número menor ao cliente: as pessoas lembram o número e esquecem o "se". Somar horas em silêncio "por segurança": escreva a faixa e o motivo. Contar 40 horas por semana quando você tem 8: olhe a sua agenda antes. Esperar a última semana para dizer que está atrasado: no exemplo, o plano já avisava depois da fatia 2.

## Segurança

É na pressão do prazo que as proteções somem. Decida hoje, sem pressa, o que nunca é cortado. Aqui são o teste do Q1, o limite para corrigir e o registro de quem corrigiu.

## Atividade guiada

1. Em `docs/plan.md`, escreva uma faixa para cada fatia do seu plano que ainda está aberta. Ao lado de cada número maior, cite o problema que você imaginou. Deixe as colunas para o tempo real e para o que você aprendeu, e preencha quando cada fatia terminar.
2. Agora uma situação inventada. Faltam seis semanas para primeiro de março, com 8 horas em cada uma. As fatias abertas são: 3 (registrar entradas e saídas), 8 a 14; 4 (transferir), 4 a 8; 5 (separar), 8 a 14; 6 (login e correções), 8 a 14; 7 (entregar), 12 a 20. Cabe? Que fatias saem da entrega de primeiro de março, e o que a loja faz enquanto isso?
3. Escreva a mensagem para Marina sobre isso, em no máximo cinco frases.

Compare com a [resposta](../answers/README.pt-BR.md#estimar-e-replanejar). Depois faça o commit da pasta `docs`: o seu plano faz parte do projeto.

## Resumo

Estime em faixas, guarde o primeiro número ao lado do real e use a diferença. Quando o trabalho não couber, corte escopo com o cliente, cedo e por escrito. O seu plano está pronto, e o próximo módulo o transforma em um desenho.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Issues e marcos](../issues-and-milestones/README.pt-BR.md)
