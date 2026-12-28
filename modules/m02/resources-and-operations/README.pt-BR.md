# Recursos e operações

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Transformar as histórias em recursos, métodos e status codes antes de escrever rotas

## Pré-requisitos

[Registros de decisões](../decision-records/README.pt-BR.md), com `docs/domain.md` e `docs/acceptance.md` abertos.

## Conceitos

Uma rota é fácil de escrever e difícil de retirar, porque outros programas começam a chamá-la. Então decida a lista de operações no papel, onde uma mudança custa uma linha. Percorra cada história e faça três perguntas:

1. **Qual é o recurso?** Geralmente um nome de `docs/domain.md`, no plural: `/products`, `/movements`.
2. **O que o cliente faz com ele?** `GET` lê e não muda nada. `POST` pede ao servidor que crie algo ou comece uma ação. `PUT` substitui o que existe naquele endereço pelo que o cliente envia.
3. **Como pode terminar?** Um sucesso, e cada recusa com o status dela.

O Stockhouse precisa de poucos status:

| Status | Significado aqui |
|---:|---|
| 200 | Feito, e aqui está o resultado |
| 201 | Algo novo foi registrado |
| 404 | Esse produto, depósito ou reserva não existe |
| 409 | A requisição é válida, mas não cabe no estado do estoque agora. Mais tarde pode caber |
| 422 | A própria requisição está errada, e amanhã vai continuar errada |

Para as regras gerais sobre endereços, há uma aula opcional, [recursos e design de URIs](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m04/resources-and-uris/README.pt-BR.md).

## Exemplos

Pegue a história da saída (R3): "quero retirar o que vendi, para que o próximo vendedor veja o número real". Dois desenhos parecem possíveis:

```text
A. PUT /balances/LAMP-E27/NORTH    "the balance is now 15"
B. POST /movements                 "10 units of LAMP-E27 left NORTH, for a sale"
```

O Norte tem 25 lâmpadas. Ana vende 10 e Bruno vende 5, ao mesmo tempo. Acompanhe cada desenho:

| Passo | A. `PUT` do saldo | B. `POST` de uma movimentação |
|---|---|---|
| Os dois leem | 25 e 25 | Não precisam ler |
| Ana envia | "Agora são 15" | "Saíram 10" |
| Bruno envia | "Agora são 20" | "Saíram 5" |
| O saldo diz | 20 | 10 |

## Resultados esperados

Com a A, a venda de Ana desaparece, e a prateleira tem 10 lâmpadas enquanto o sistema diz 20. O cliente fez a subtração com um número antigo. Com a B, o cliente diz o que aconteceu, e o servidor, que tem o número atual, faz a conta. Ele também recebe o motivo, de que o R7 precisa.

Então a primeira linha do contrato está pronta. Não existe endereço para escrever um saldo, e isso é de propósito:

| Operação | Sucesso | Recusas |
|---|---|---|
| `POST /movements` | 201 | 404 código desconhecido, 409 unidades insuficientes, 422 quantidade de 0 ou -5 |

O `POST` tem o próprio custo: se o cliente repete a requisição porque a resposta se perdeu, a saída acontece duas vezes. O Q2 já pede uma solução, e o M04 a constrói.

## Erros comuns

Copiar as tabelas para os endereços: Marina nunca pediu para editar uma linha. Colocar a ação no endereço de tudo, como `/createMovement`: o método já diz isso. Responder 200 com "erro" no corpo: um programa que lê o status acredita que a venda aconteceu.

## Segurança

Marque agora que operações mudam alguma coisa. No M05 cada uma vai precisar de uma pessoa e de um papel, e uma rota que ninguém listou é uma rota que ninguém protege.

## Atividade guiada

Crie `docs/api.md` com a tabela de operações. Comece pela linha acima e acrescente o que estas histórias pedem:

1. Listar os produtos e dizer quantas unidades de um produto há em cada depósito (R2).
2. Mover 10 lâmpadas do Norte para o Sul (R4). É uma operação ou duas movimentações enviadas pelo cliente?
3. Separar unidades e depois liberar ou entregar (R5).
4. Corrigir um saldo errado (R6) e explicar um saldo com o histórico (R7).

Para cada operação, escreva o sucesso e as recusas. Os campos do corpo vêm depois, com cada rota. Compare com a [resposta](../answers/README.pt-BR.md#recursos-e-operações).

## Resumo

Comece pela história, não pela tabela. O cliente diz o que aconteceu, o servidor calcula, e o status diz como terminou.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Registros de decisões](../decision-records/README.pt-BR.md) · [Próxima: Um só formato de erro](../one-error-format/README.pt-BR.md)
