# Revisar o desenho

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Percorrer cada história no papel e encontrar o que o desenho não responde

## Pré-requisitos

[Contrato e compatibilidade](../contract-and-compatibility/README.pt-BR.md), com todos os seus documentos: requisitos, exemplos de aceite, nomes, decisões e contrato.

## Conceitos

Cada documento pode parecer certo sozinho, e o conjunto ainda pode ter um buraco. A reserva está nos nomes, a saída está no contrato, e ninguém escreveu o que uma faz com a outra. Ler tudo de novo raramente encontra isso, porque cada página faz sentido.

Um percurso no papel encontra. Você pega um exemplo com números de verdade e faz o papel do computador. Em cada passo só pode usar o que está escrito:

1. Escreva o estado de antes: saldos, reservas e histórico.
2. Envie a operação do contrato e siga cada passo.
3. Escreva o estado de depois e a resposta, e compare com o esperado.
4. Quando você precisar dizer "é óbvio que", pare. Você encontrou algo que não está escrito.

Um buraco encontrado aqui custa uma frase. Depois do M03 pode custar uma migração. Um percurso tem limites: ele encontra o que falta para as histórias que você tem, e não a história que ninguém contou a você.

## Exemplos

Percorra uma transferência (R4). O Norte tem 25 lâmpadas, o Sul tem 3, e alguém move 10 do Norte para o Sul:

| Pergunta | O que os documentos dizem |
|---|---|
| Que operação? | `POST /transfers`, com 201 |
| Que saldos mudam? | O Norte vai para 15 e o Sul para 13, os dois juntos ou nenhum |
| O que entra no histórico? | Duas movimentações, -10 no Norte e +10 no Sul |
| Com que motivo? | `purchase`, `sale` ou `correction`, e nenhum deles é verdade |
| E se o cliente repetir a requisição? | O Q2 diz que o estoque muda uma vez, e o contrato não diz como o cliente marca uma repetição |

## Resultados esperados

Os números funcionam, e o percurso encontra dois buracos reais no desenho deste guia. Nenhum impede o M03, que cria produtos, saldos e movimentações simples. Então eles não são resolvidos na pressa. Vão para uma lista no fim de `docs/api.md`, cada um com o momento em que precisa ter resposta:

```markdown
## Open questions

- Which reason do the two movements of a transfer have? Before the transfer slice, in 0.3.
- How does a client say "this is the same request again"? Before the first `POST` is used, in 0.3.
```

Uma revisão que termina com perguntas abertas é uma boa revisão. O perigo é uma pergunta que só você lembra.

## Erros comuns

Percorrer só o caso feliz: os buracos moram nas recusas. Corrigir o desenho na cabeça enquanto percorre: escreva a frase que falta, porque quem ler depois não tem a sua cabeça. Continuar até não sobrar nenhuma pergunta: pare quando a próxima fatia puder começar.

## Segurança

Faça um percurso como alguém que quer trapacear ou que se engana: retirar -5, liberar a reserva de outra pessoa, enviar a mesma entrega duas vezes. Escreva o que o desenho responde hoje. Quem pode fazer cada coisa é decidido no M05, mas a pergunta já pode entrar na lista.

## Atividade guiada

Uma pessoa da equipe escreveu os passos de uma saída. O texto tem um buraco plantado:

```text
POST /movements, for a sale

1. If the quantity is less than 1: 422, invalid-request.
2. Find the product and the warehouse. If one is missing: 404, not-found.
3. Lock the row of the balance and read it.
4. If the quantity is greater than the balance: 409, not-enough-units,
   with the balance in the field "available".
5. Subtract the quantity and add one movement, in the same transaction.
6. Answer 201.
```

1. Percorra os seis exemplos da saída, que estão no seu `docs/acceptance.md`: retirar 10, 25 e 26 de 25 lâmpadas; retirar 10 de 25 com 20 separadas; retirar 0 ou -5; e 20 vendedores retirando 1 de 5. Escreva o estado de depois e a resposta de cada um.
2. Que exemplo dá um resultado errado? Corrija os passos e diga qual dos seus documentos já tinha a resposta.
3. O Norte tem 25 lâmpadas e nada separado. Ao mesmo tempo, alguém vende 10 e outra pessoa separa 20. O que a operação `POST /reservations` precisa fazer para a sua correção funcionar?

Faça o commit dos seus documentos: eles são o plano do M03 e do M04. Compare com a [resposta](../answers/README.pt-BR.md#revisar-o-desenho).

## Resumo

Faça o papel do computador com números de verdade e use só o que está escrito. Corrija os buracos que impedem a próxima fatia e dê um prazo aos outros.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Contrato e compatibilidade](../contract-and-compatibility/README.pt-BR.md)
