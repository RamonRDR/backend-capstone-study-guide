# Escrever requisitos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escrever requisitos funcionais e de qualidade que outra pessoa consiga conferir

## Pré-requisitos

[Fazer as perguntas certas](../asking-the-right-questions/README.pt-BR.md), com as respostas de Marina em `docs/requirements.md`.

## Conceitos

Marina escreveu "um sistema moderno que nunca falhe". Se você entrega em primeiro de março e ela diz "isto não é moderno", quem tem razão? Ninguém sabe dizer. Um **requisito** é uma frase que encerra esse tipo de discussão: alguém que não conhece você consegue olhar o serviço e responder sim ou não.

Existem dois tipos:

- **Funcional:** o que o serviço faz. "Mover unidades entre depósitos."
- **De qualidade:** quão bem ele faz. Precisa de um número ou de uma situação, e de um jeito de conferir.

Um teste útil é perguntar: "o que eu mostraria para provar que isto não foi atendido?" Para "nunca deixar um saldo ficar abaixo de zero", você mostraria um saldo de -3. Para "moderno", não há nada para mostrar.

Dê a cada requisito um ID curto e escreva de onde ele veio. O ID permite que um teste, uma issue ou um commit aponte para ele. A origem protege você: um requisito que não veio de nenhuma frase nem de nenhuma resposta pode ser só um desejo seu. Isso tem um custo, porque a lista precisa mudar quando Marina muda de ideia. Então mantenha tudo em uma página.

## Exemplos

A frase 3 da mensagem diz que dois vendedores olharam o mesmo número e venderam 12 lâmpadas que não existiam. Ela gera dois requisitos:

| ID | Requisito | Origem ou verificação |
|---|---|---|
| R3 | Registrar entradas e saídas, e nunca deixar um saldo ficar abaixo de zero | Da frase 3 |
| Q1 | Com 20 saídas simultâneas de 1 unidade e 5 unidades em estoque, exatamente 5 são aceitas | Conferido por um teste automatizado |

Compare com duas versões mais fracas da mesma ideia. "O sistema deve ser confiável" não dá para conferir. "O sistema deve bloquear a linha do saldo" dá para conferir, mas é uma solução, e fecha uma escolha que você ainda não estudou.

## Resultados esperados

R3 e Q1 parecem iguais, e os dois são necessários. Um vendedor sozinho consegue provar o R3 em um dia comum, e o serviço ainda pode falhar no Q1 em um dia cheio. Os números 20 e 5 são nossos: pequenos o bastante para um teste e grandes o bastante para provocar o problema. A palavra "exatamente" também importa: aceitar 3 perderia vendas.

## Erros comuns

Inventar um número para parecer sério: "responde em 200 ms" só é útil se alguém espera a resposta e você vai medir. Marina nunca reclamou de velocidade, então esse requisito ainda não existe. Juntar três requisitos com "e também": um pode estar pronto enquanto os outros não estão. Escrever as telas e tabelas da sua solução: um requisito diz o quê, e o desenho diz como.

## Segurança

Escreva também o que precisa ser limitado, não só o que precisa ser possível. "Um saldo pode ser corrigido" é perigoso. "Só gerentes corrigem um saldo, e o serviço registra quem corrigiu" protege a loja, e veio da mesma frase.

## Atividade guiada

1. Diga o que há de errado em cada frase e reescreva ou tire: (a) "O sistema nunca falha." (b) "A lista de saldos abre rápido." (c) "O serviço tem um índice no código do produto." (d) "O projeto é fácil para quem chega à equipe."
2. Em `docs/requirements.md`, escreva o R3 e o Q1. Depois escreva os requisitos funcionais que vêm das frases 1, 2, 4, 5 e 6, cada um com a origem.
3. Escreva um requisito de qualidade, com a verificação, para cada situação: a conexão de um vendedor cai, e a mesma requisição é enviada de novo; o banco para por um minuto e volta.

Só depois compare com a [resposta](../answers/README.pt-BR.md#escrever-requisitos), e use os números dela, porque as próximas aulas citam esses números.

## Resumo

Um requisito pode ser conferido por outra pessoa, diz de onde veio e deixa a solução em aberto. Quando uma palavra como "moderno" não tem verificação, ache a preocupação por trás dela ou deixe de fora.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Fazer as perguntas certas](../asking-the-right-questions/README.pt-BR.md) · [Próxima: Critérios de aceite](../acceptance-criteria/README.pt-BR.md)
