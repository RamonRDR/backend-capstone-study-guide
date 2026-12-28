# Fatias verticais

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Dividir o trabalho em fatias que vão da requisição ao banco e podem ser mostradas

## Pré-requisitos

[Riscos e incertezas](../risks-and-unknowns/README.pt-BR.md), com os riscos em `docs/plan.md`.

## Conceitos

O jeito natural de dividir um serviço é por camadas: primeiro todas as tabelas, depois todas as regras, depois todas as rotas. Parece organizado. Mas, até a última camada ficar pronta, nada funciona, ninguém consegue testar, e todos os mal-entendidos esperam pela última semana.

Uma **fatia vertical** corta na outra direção. Ela pega uma coisa pequena que alguém quer e faz por completo: a requisição, a regra, a tabela e o teste. Uma fatia é boa quando você consegue terminar esta frase: "quando ela estiver pronta, Marina consegue ver que..."

Duas regras dão a ordem. Uma fatia de que as outras precisam vem primeiro. Entre as que sobram, vem primeiro a de maior risco, porque ela ainda pode mudar o plano.

Fatias têm um custo. Você abre os mesmos arquivos muitas vezes, e uma tabela feita para a primeira fatia pode precisar mudar na terceira. É por isso que o M03 ensina a mudar uma tabela com segurança. Em troca, se o tempo acabar antes, você tem um serviço pequeno que funciona, e não três camadas que não se encontram.

## Exemplos

O mesmo trabalho, dividido de dois jeitos. As semanas são um exemplo:

| Fim da semana | Por camadas | Por fatias |
|---:|---|---|
| 1 | Todas as tabelas | Ver quantas unidades existem em cada depósito |
| 2 | Todas as regras | Registrar uma entrada e uma saída, e recusar a lâmpada 26 |
| 3 | Todas as rotas | Mover unidades entre depósitos |
| 4 | Todos os testes | Separar unidades |

## Resultados esperados

Imagine que Marina diga na primeira demonstração: "também preciso ver os produtos que estão zerados". Por fatias, ela diz isso no fim da semana 1, e uma consulta muda. Por camadas, ela diz no fim da semana 3, e a mudança atravessa tudo o que foi construído.

Agora imagine que a semana 4 não existe. Por fatias, a loja continua separando unidades à mão, como faz hoje, e usa o resto. Por camadas, ela recebe um serviço sem testes.

## Erros comuns

Chamar uma camada de fatia: "as tabelas de reservas" não mostra nada a Marina. Uma fatia grande demais: "movimentações, transferências e reservas" são três, e o "e" entrega isso. Deixar o teste para uma fatia final: a fatia só está pronta quando os exemplos de aceite dela passam. Começar pela fatia mais fácil porque dá uma sensação boa: o maior risco continua escondido.

## Segurança

Uma fatia que funciona convida alguém a usar. Até o login chegar, quem alcança o serviço consegue mudar os números. Mostre as primeiras fatias na sua máquina, com dados inventados, e diga por que ainda não estão prontas para a loja.

## Atividade guiada

1. Um plano tem quatro passos: "criar todas as tabelas", "escrever o código das reservas", "registrar uma saída e recusar quando não há o suficiente" e "escrever os testes". Quais são fatias? Troque os outros por fatias.
2. Em `docs/plan.md`, escreva as fatias do Stockhouse, do primeiro início do serviço até a entrega. Para cada uma: a ordem, o que dá para mostrar e que requisitos ela atende. Confira se cada um, de R1 a R7 e de Q1 a Q4, aparece uma vez.
3. Escolha duas fatias vizinhas e explique, em uma frase, por que elas não podem trocar de lugar, ou por que podem.

Compare com a [resposta](../answers/README.pt-BR.md#fatias-verticais).

## Resumo

Divida o trabalho pelo que dá para mostrar, não pelas partes do código. Primeiro o que as outras precisam, depois o que tem mais risco. Se o tempo acabar, o que está pronto funciona.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Riscos e incertezas](../risks-and-unknowns/README.pt-BR.md) · [Próxima: Issues e marcos](../issues-and-milestones/README.pt-BR.md)
