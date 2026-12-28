# Escolher entre alternativas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Comparar dois desenhos pelos requisitos que atendem e pelo custo de mudar depois

## Pré-requisitos

[Camadas e dependências](../layers-and-dependencies/README.pt-BR.md), e o seu `docs/requirements.md`. Esta aula só precisa de papel.

## Conceitos

"Que desenho é melhor?" não tem resposta. Melhor para quê? Duas perguntas tornam a comparação útil:

1. **Que requisitos cada um atende?** Use a lista que você escreveu no M01, com os números. Uma vantagem que não atende a nenhum requisito não conta.
2. **Se eu estiver errado, quanto custa mudar depois?** Algumas escolhas se desfazem em uma tarde. Outras perdem algo que não volta mais, quase sempre dados.

A segunda pergunta também diz quanto tempo pensar. Se a mudança é barata, escolha a alternativa mais simples e siga. Guarde a comparação longa para o que é caro de desfazer: os dados, o contrato com os clientes e a direção das camadas.

## Exemplos

O saldo é o coração do Stockhouse, e há dois jeitos óbvios de guardá-lo. Em um caso inventado, o Norte compra 40 lâmpadas e vende 15:

```text
A. Only the number        B. Only the history
   LAMP  NORTH  25           LAMP  NORTH  +40  purchase
                             LAMP  NORTH  -15  sale
```

Agora a comparação, um requisito em cada linha:

| Requisito | A. Só o número | B. Só o histórico |
|---|---|---|
| R2, dizer o saldo | Ler uma linha | Somar todas as linhas, e há mais a cada mês |
| Q1, 20 vendas ao mesmo tempo | Existe uma linha que o banco pode travar | Não existe uma linha do saldo, só as do histórico |
| R7, explicar o saldo | Não é possível | É a própria explicação |
| Custo de mudar depois | O passado se perde: ninguém consegue criar as linhas que não foram registradas | Baixo: somar tudo uma vez e guardar o resultado |

## Resultados esperados

A alternativa A falha no R7, e o erro dela não tem conserto. A B atende ao R7, mas dificulta o Q1 e o R2. Quando cada alternativa falha em algo de que você precisa, procure uma terceira: guardar os dois. Uma saída acrescenta uma linha ao histórico e muda o número, as duas coisas juntas ou nenhuma.

A terceira alternativa também tem um preço. O mesmo fato agora está em dois lugares, e eles podem discordar se algum código mudar só um. Então a escolha traz dois deveres: o histórico é a verdade, e algo precisa procurar divergências. O M03 constrói essa verificação.

## Erros comuns

Comparar a alternativa de que você gosta com uma ruim: uma comparação injusta não convence ninguém que leia depois. Dar notas de 1 a 5 e somar: um requisito que falhou some dentro da média. Escolher a alternativa que "escala" quando nenhum requisito pede isso.

## Segurança

Inclua na comparação o que cada desenho guarda sobre pessoas. Um histórico também diz quando cada pessoa trabalhou e vendeu. Registre o que um requisito pede, como quem corrigiu um saldo no R6, e nada "por via das dúvidas".

## Atividade guiada

Agora outra escolha. Um cliente pede à Lumen que separe 20 lâmpadas, e o Norte tem 25. Dois desenhos:

- **A.** Subtrair na hora. O saldo vira 5, com uma linha de -20 no histórico. Se o cliente desistir, acrescentar uma linha de +20.
- **B.** Deixar o saldo em 25 e registrar uma reserva de 20. O que pode ser vendido é a diferença, 5.

Monte a tabela para R2, R3, R5 e R7 e acrescente a linha do custo de mudar depois. Então escolha uma e escreva o que a sua escolha dificulta. Guarde a tabela: decisões como esta ganham uma página na próxima aula. Compare com a [resposta](../answers/README.pt-BR.md#escolher-entre-alternativas).

## Resumo

Compare por requisito e pelo custo de estar errado. Se as duas alternativas falham em algo importante, procure uma terceira e diga quanto ela custa.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Camadas e dependências](../layers-and-dependencies/README.pt-BR.md) · [Próxima: Registros de decisões](../decision-records/README.pt-BR.md)
