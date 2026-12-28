# Critérios de aceite

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Descrever o resultado esperado de uma história com exemplos, inclusive uma recusa

## Pré-requisitos

[Escrever requisitos](../requirements/README.pt-BR.md), com R1 a R7 e Q1 a Q4 em `docs/requirements.md`.

## Conceitos

"Nunca deixar um saldo ficar abaixo de zero" parece claro. Mas o Norte tem 25 lâmpadas e alguém pede 26. O serviço recusa tudo ou entrega 25? O que o vendedor lê? A tentativa fica registrada? Duas pessoas programariam duas coisas diferentes, e as duas diriam que o R3 está pronto.

**Critérios de aceite** são exemplos que fecham essas dúvidas antes do código. Cada um tem três partes: o que existe antes, uma ação e o resultado esperado. Números concretos são melhores que palavras, porque "uma saída normal" significa uma coisa diferente para cada leitor.

Os exemplos pertencem a uma **história**, uma frase que diz quem precisa e por quê. Para escolher, olhe quatro lugares:

1. O caso comum.
2. O último valor aceito e o primeiro recusado.
3. Um pedido que nunca faz sentido, como uma quantidade negativa.
4. A situação que causou o problema do cliente.

Exemplos não cobrem tudo, e quarenta deles esconderiam os importantes. De cinco a oito por história costumam bastar.

## Exemplos

A história do R3, escrita com Marina: "Como vendedor, quero registrar a saída do que vendi, para que o próximo vendedor veja o número real." Os três primeiros exemplos:

| Antes | Ação | Esperado |
|---|---|---|
| O Norte tem 25 lâmpadas | Retirar 10 | Aceito. O Norte tem 15, e o histórico tem mais uma linha, com -10 |
| O Norte tem 25 lâmpadas | Retirar 25 | Aceito. O Norte tem 0 |
| O Norte tem 25 lâmpadas | Retirar 26 | Recusado, e a resposta diz que 25 estão disponíveis. O Norte continua com 25, e o histórico não muda |

## Resultados esperados

As três linhas respondem às perguntas do começo. Nada é entregue em parte, o vendedor lê quantas unidades restam, como Marina pediu, e uma tentativa recusada não entra no histórico. Esta última parte é a que as pessoas esquecem: uma recusa tem dois resultados, o que o vendedor vê e **o que não mudou**.

Os exemplos não citam endereço, código de status nem tabela. Marina consegue ler e dizer "sim" ou "não, assim não". Em um marco mais adiante, cada linha vira um teste automatizado.

## Erros comuns

Só o caminho feliz: tirar 10 de 25 funciona também no serviço errado. "Aparece um erro" como resultado esperado: uma queda também é um erro, então diga o que a pessoa lê. Duas ações em um exemplo: quando ele falha, você não sabe qual falhou. Pular o limite exato: muitos defeitos moram entre 25 e 26.

## Segurança

Use clientes e quantidades inventados nos exemplos. Eles serão copiados para testes, issues e demonstrações, e um nome real em um deles acaba em muitos lugares.

## Atividade guiada

1. Crie `docs/acceptance.md` com a história e os três exemplos. Depois acrescente três linhas: as unidades separadas, uma quantidade que nunca faz sentido e o dia das 12 lâmpadas. Na primeira, o Norte tem 25 lâmpadas, 20 delas estão separadas, e um vendedor quer 10.
2. Escreva a história e quatro exemplos do R4, mover unidades entre depósitos. Dois deles devem ser recusas.
3. Um serviço aceita a saída de 26 e deixa o Norte com 0. Que linha pega isso? Que erro ainda passaria se essa linha terminasse na palavra "Recusado"?

Compare com a [resposta](../answers/README.pt-BR.md#critérios-de-aceite).

## Resumo

Um critério de aceite é um exemplo com um estado antes, uma ação e um resultado esperado. Inclua o limite exato e uma recusa, e diga o que a recusa deixa intacto.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Escrever requisitos](../requirements/README.pt-BR.md) · [Próxima: Escopo e o que fica fora](../scope-and-non-goals/README.pt-BR.md)
