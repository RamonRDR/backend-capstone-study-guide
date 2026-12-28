# Um só formato de erro

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Definir erros com que um cliente consegue agir sem ler o texto da mensagem

## Pré-requisitos

[Recursos e operações](../resources-and-operations/README.pt-BR.md), com o seu `docs/api.md`, e o serviço do 0.1 pronto para rodar.

## Conceitos

O status 409 diz que a requisição não cabe no estado atual. Ele não diz por quê. A tela de quem vende precisa saber mais: faltam unidades ou a reserva já foi encerrada? No primeiro caso, ela pode oferecer as unidades que restam. No segundo, precisa ler a reserva de novo.

Um erro tem dois leitores. Um programa precisa de um valor que nunca muda. Uma pessoa precisa de uma frase que ajude. Se só existe a frase, o programa começa a procurar palavras nela e quebra no dia em que alguém melhora o texto.

Você não precisa inventar um formato. A [RFC 9457](https://datatracker.ietf.org/doc/html/rfc9457) define um para HTTP, com o tipo de mídia `application/problem+json`:

| Campo | Para quem | O que diz |
|---|---|---|
| `type` | Programa | Que problema é este. É uma URI, e o cliente decide por ela |
| `status` | Programa | O mesmo número do status HTTP |
| `title` | Pessoa | Um nome curto, o mesmo toda vez que esse problema acontece |
| `detail` | Pessoa | O que aconteceu desta vez |
| Campos extras | Programa | Os dados para o próximo passo, como `available` |

A RFC diz que os clientes não devem extrair dados de `detail` e que precisam ignorar os campos extras que não conhecem. O custo de um só formato é que você precisa trazer para ele também os erros que o framework cria sozinho. Há uma discussão mais longa na aula opcional [projetando erros consistentes](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m04/error-design/README.pt-BR.md).

## Exemplos

Primeiro, veja o que o seu serviço diz hoje. Inicie-o e, em outro terminal, peça um endereço que não existe e depois use um método errado. No PowerShell, escreva `curl.exe`:

```bash
curl -i http://127.0.0.1:8000/products
curl -i -X POST http://127.0.0.1:8000/health
```

Agora o plano para o terceiro exemplo de `docs/acceptance.md`: o Norte tem 25 lâmpadas, e alguém tenta retirar 26.

```json
{
  "type": "/problems/not-enough-units",
  "title": "Not enough units",
  "status": 409,
  "detail": "25 units of LAMP-E27 are available in NORTH.",
  "available": 25
}
```

## Resultados esperados

As respostas do 0.1, encurtadas para o status, o tipo do conteúdo e o corpo:

```text
HTTP/1.1 404 Not Found
content-type: application/json
{"detail":"Not Found"}

HTTP/1.1 405 Method Not Allowed
content-type: application/json
{"detail":"Method Not Allowed"}
```

Isto foi executado no Linux com o PostgreSQL 17 no Docker. O FastAPI escreveu esses corpos, e neles não há `type`. Se amanhã `GET /products/LAMP-E99` também respondesse "Not Found" assim, um cliente não conseguiria separar um endereço errado de um produto que não existe. O erro planejado pode ser usado sem ler nenhuma frase: o programa compara `type`, lê `available` e oferece 25.

## Erros comuns

Um `type` diferente para cada produto: ele dá nome ao tipo de problema, e o produto vai em `detail`. Um `type` chamado `error` para tudo: o cliente volta a ler texto. Um `status` no corpo diferente do verdadeiro: ninguém sabe em qual acreditar. Cinquenta tipos no primeiro dia: crie um quando o cliente for fazer algo diferente.

## Segurança

O `detail` vai para o outro lado da rede. Ele explica como corrigir a requisição e nunca leva SQL, um caminho de arquivo ou o texto de uma exceção. Isso fica no log do serviço.

## Atividade guiada

Acrescente uma seção "Erros" ao seu `docs/api.md`. Para cada situação, decida o `type`, o status e o que o cliente pode fazer. Diga se precisa de um campo extra:

1. Alguém pede os saldos de `LAMP-E99`, que não existe.
2. Alguém retira -5 unidades.
3. Alguém entrega uma reserva que outra pessoa liberou há um minuto.

Depois avalie duas mudanças: Marina pede um `title` mais simpático, e uma pessoa da equipe quer renomear `available` para `left`. Qual delas quebra um cliente escrito corretamente? Compare com a [resposta](../answers/README.pt-BR.md#um-só-formato-de-erro).

## Resumo

`type` e os campos extras são para o programa e ficam iguais. `title` e `detail` são para pessoas e podem melhorar. Toda recusa usa o mesmo formato.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Recursos e operações](../resources-and-operations/README.pt-BR.md) · [Próxima: Contrato e compatibilidade](../contract-and-compatibility/README.pt-BR.md)
