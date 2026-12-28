# Dar nome ao domínio

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escolher um nome para cada ideia do negócio e usá-lo no código, no banco e na API

## Pré-requisitos

[Estimar e replanejar](../../m01/estimating-and-replanning/README.pt-BR.md), com os seus documentos em `my-stockhouse/docs/`.

## Conceitos

Antes de desenhar tabelas ou endereços, olhe para as palavras. A mesma palavra vai para o código, o banco, a API e a conversa com Marina. Se cada lugar usa uma diferente, todo mundo traduz o tempo todo, e uma tradução errada vira defeito.

Dois problemas aparecem em quase todo projeto:

- **Duas palavras para uma ideia.** A tabela diz `products` e a API diz `items`. Quem chega pergunta qual é a diferença, e não existe nenhuma.
- **Uma palavra para duas ideias.** Este é pior, porque ninguém pergunta. Duas pessoas concordam com uma frase e saem com números diferentes.

O remédio é uma página, `docs/domain.md`, com três colunas: o nome, o que ele significa em uma frase, e os nomes que você não vai usar. A terceira coluna é a que mais evita discussões. A página custa um pouco de cuidado: quando um nome muda, ele muda em todo lugar no mesmo commit.

## Exemplos

Marina liga para o depósito e pergunta: "quanto temos de estoque da lâmpada?" Na prateleira do Norte há 25 lâmpadas, e 20 delas estão separadas para um cliente.

| Quem responde | O que entendeu | Número |
|---|---|---:|
| A pessoa que conta a prateleira | Tudo o que está no depósito | 25 |
| A pessoa que vende | O que ainda pode ser vendido | 5 |

## Resultados esperados

As duas respostas estão certas, e uma delas causa uma venda errada. Então "estoque" fica só na conversa, e o projeto ganha dois nomes:

| Nome | Significado | Não usar |
|---|---|---|
| `balance` | Quantas unidades de um produto estão em um depósito agora (saldo) | `stock`, `amount` |
| `available` | O saldo menos o que está separado (disponível) | `free` |

O código deste guia é em inglês. Se o seu cliente fala outra língua, deixe a palavra dele ao lado do nome, para ninguém precisar adivinhar o par.

## Erros comuns

Escolher nomes a partir da tecnologia: "registro" e "dados" não dizem nada sobre lâmpadas. Escrever uma página com 40 palavras: dê nome só ao que os requisitos usam. Usar "transação" para uma entrada de lâmpadas: neste projeto a palavra é do banco, e misturar as duas coisas deixa o M04 muito difícil de ler.

## Segurança

Nomes aparecem em endereços, erros e logs. Não monte um código com dados pessoais, como uma reserva com o nome do cliente. Use um código ou um número que não signifique nada fora do sistema.

## Atividade guiada

1. Leia o seu `docs/requirements.md` e escreva `docs/domain.md`, com as três colunas. Além de `balance` e `available`, você precisa de nomes para: a coisa que é vendida, o lugar, uma mudança de um saldo, por que a mudança aconteceu e as unidades separadas.
2. Uma pessoa da equipe enviou os nomes abaixo. Para cada linha, diga qual dos dois problemas ela tem, ou que está certa, e escreva a correção.

```text
a. table: warehouses        address: /depots
b. column: balances.stock   error field: "stock": 5
c. table: movements         address: /movements
d. "The sku of a lamp changes when the supplier changes."
```

Compare com a [resposta](../answers/README.pt-BR.md#dar-nome-ao-domínio).

## Resumo

Um nome para cada ideia, e uma ideia para cada nome. Escreva a página antes das tabelas e dos endereços, e inclua os nomes que você recusa.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Camadas e dependências](../layers-and-dependencies/README.pt-BR.md)
