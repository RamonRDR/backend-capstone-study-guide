# Revisão com rubrica

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Receber uma revisão com rubrica, responder a cada ponto e registrar o que vai mudar

## Pré-requisitos

[A demonstração](../the-demonstration/README.pt-BR.md), com as suas páginas em `docs` em commits. Se possível, alguém que olhe o seu projeto por cerca de uma hora.

## Conceitos

Pergunte a um amigo "o que você acha do meu projeto?" e você recebe "muito bom!". A pergunta não permite outra coisa. Uma **rubrica** é uma lista de pontos, cada um com o que olhar e uma escala pequena, para que a pessoa olhe em vez de ser gentil:

| Pontos | Significado |
|---:|---|
| 0 | Não existe |
| 1 | Existe, com falhas que importam |
| 2 | Funciona, e há prova |

A outra metade é sua. Cada ponto recebe uma de três respostas: **mudou**, com o commit; **vai mudar**, com uma issue; **não vai mudar**, com o motivo. "Obrigado" não é uma resposta, nem explicar que a pessoa não entendeu. Se ela não entendeu, uma página falhou.

Você não é obrigado a aceitar tudo. Uma recusa com motivo mostra mais do que dez mudanças feitas para agradar.

## Exemplos

Estas são três linhas de uma revisão do Stockhouse 1.0, o marco a que você está chegando. Quem revisa é inventado. O que foi visto é real, e você pode repetir:

| Ponto | Pontos | O que foi visto |
|---|---:|---|
| Os limites estão escritos | 1 | Fingi que Marina esqueceu a senha. Nenhum comando troca uma senha, `add marina manager` diz que já existe esse usuário, e nenhuma página admite isso |
| O código pode ser mudado | 1 | Procurei onde entraria um motivo novo, "return" (devolução). Se alguém esquece `change_for`, uma devolução tira unidades em vez de repor |
| O acesso está fechado | 1 | Enviei muitos logins errados, e nada me parou |

## Resultados esperados

Quem escreveu o projeto responde:

| Ponto | Resposta |
|---|---|
| Senha esquecida | **Vai mudar**, issue "Trocar a senha de uma pessoa com um comando". Até lá, entra na lista do que falta |
| Um motivo novo | **Não vai mudar** agora. A API e a tabela recusam um motivo desconhecido, então ninguém consegue registrar uma devolução hoje. Quem acrescentar começa por um teste de `change_for` |
| Tentativas sem limite | **Vai mudar** antes de o serviço sair desta máquina. Já é o primeiro item aberto em `docs/security.md` |

A primeira linha é a mais valiosa: quem escreveu tinha lido o projeto cem vezes e nunca esqueceu uma senha. A terceira não achou nada novo, e isso é uma boa notícia sobre a página. Ninguém somou os pontos. Um total esconde qual deles é 0.

## Erros comuns

Responder na hora: leia tudo, espere algumas horas e só então escreva. Mudar tudo o que foi pedido, também o que piora o projeto. Pedir uma revisão de "tudo": entregue a rubrica e uma hora. Preencher a rubrica por conta própria e chamar isso de revisão: é útil, mas é uma evidência mais fraca, então diga quem preencheu.

## Segurança

Dê a quem revisa o repositório e os dados de prática, nunca acesso a um serviço em uso ou aos seus segredos. A pessoa tenta logins errados só na própria cópia. Se a revisão encontra uma fraqueza em um serviço que as pessoas já usam, ela não vai para uma página pública antes da correção.

## Atividade guiada

1. Antes da sua própria revisão, treine a resposta. Estes quatro comentários chegaram sobre o Stockhouse. Para cada um, confira se é verdade, escolha uma das três respostas e escreva:

- "Você deveria guardar os tokens no Redis. Todo mundo faz assim."
- "Não achei teste de duas vendas ao mesmo tempo, e esse era o ponto principal."
- "Provoquei uma venda recusada e olhei o log. Ele não diz qual era o produto."
- "A porta 5433 estava em uso na minha máquina, e perdi dez minutos."

2. Crie `docs/review.md` com uma tabela: ponto, o que olhar, pontos, o que foi visto, a sua resposta. Use estes oito pontos e escreva o que olhar em cada um: o pedido foi atendido; o estoque está certo; o código pode ser mudado; os testes percebem; o acesso está fechado; inicia do zero; pode ser operado; os limites estão escritos.
3. Entregue a quem vai revisar, receba sem se defender e responda a todas as linhas. Sem ninguém, espere um dia e preencha como se o projeto fosse de outra pessoa. Faça as mudanças pequenas, abra uma issue para cada "vai mudar" e faça um commit da página.

Compare com a [resposta](../answers/README.pt-BR.md#revisão-com-rubrica). Para a revisão de uma mudança no GitHub, veja [code review](https://github.com/RamonRDR/git-study-guide/blob/v1.0.0/professional-workflows/08-code-review/README.pt-BR.md).

## Resumo

Uma rubrica faz quem revisa olhar, e três respostas possíveis fazem você decidir: mudou, vai mudar, não vai mudar. Registre todas, também as desconfortáveis.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: A demonstração](../the-demonstration/README.pt-BR.md) · [Próxima: Fechar a versão 1.0.0](../closing-version-one/README.pt-BR.md)
