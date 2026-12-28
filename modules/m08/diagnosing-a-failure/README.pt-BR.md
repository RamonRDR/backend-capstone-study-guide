# Diagnosticar uma falha

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar com evidência a camada que falhou antes de mudar qualquer código

## Pré-requisitos

[Logs que respondem perguntas](../logs-that-answer-questions/README.pt-BR.md), com tudo em commits e o serviço escrevendo em `../service.log`.

## Conceitos

"O sistema caiu" é o que uma pessoa sente. Podem ser seis coisas diferentes, e cada uma se corrige em outro lugar. Se você abre o código primeiro, vai achar algo para mudar, porque sempre existe, e a falha continua.

Faça uma pergunta para cada camada, de fora para dentro, e pare na primeira resposta ruim:

| Camada | Pergunta | Evidência |
|---|---|---|
| 1. Processo | Está no ar, e é a versão que eu penso? | `GET /health` |
| 2. Prontidão | Consegue trabalhar agora? | `GET /ready` |
| 3. Banco | Por que não responde? | O campo `reason` na linha `database unavailable` |
| 4. Migração | Tem as tabelas desta versão? | `database not migrated` em `/ready` |
| 5. Requisição | O serviço falhou ou recusou? | O status da linha com o número |
| 6. Regra | A recusa, ou o número, está certo? | O histórico e os exemplos de aceite |

Cada pergunta custa segundos. Anote a evidência antes de mudar qualquer coisa: reiniciar pode esconder a falha junto com a causa.

## Exemplos

Duas falhas que parecem iguais para Ana. Pare o serviço, defina um endereço com a senha errada e inicie de novo. No Bash e no PowerShell, com a sua porta:

```bash
export STOCKHOUSE_DATABASE_URL="postgresql+psycopg://stockhouse:wrong@127.0.0.1:5433/stockhouse"
```

```powershell
$env:STOCKHOUSE_DATABASE_URL = "postgresql+psycopg://stockhouse:wrong@127.0.0.1:5433/stockhouse"
```

No outro terminal, pergunte às camadas e tente fazer login:

```bash
python call.py nobody GET /health
python call.py nobody GET /ready
python call.py nobody POST /login username=ana password=practice-only
```

Depois repita com a senha certa e a porta 1, onde nada escuta. É assim que um banco parado aparece, e funciona sem Docker.

## Resultados esperados

As três respostas foram iguais nas duas vezes, exceto os números das requisições. Executado no Linux com PostgreSQL 17 no Docker:

```text
200 {"status":"ok","version":"0.6.0"} 4f1e7aa15159c824
503 {"status":"database unavailable"} 19fc55f9422fcb54
503 {"type":"/problems/unavailable","title":"The service cannot work now","status":503,"detail":"Nothing was changed. Try again later."} 43a41db0e18dd67a
```

O log separa as duas. Este é o campo `reason` da primeira execução e da segunda:

```text
connection failed: connection to server at "127.0.0.1", port 5433 failed: FATAL:  password authentication failed for user "stockhouse"
connection failed: connection to server at "127.0.0.1", port 1 failed: Connection refused
```

No primeiro caso o banco está no ar e diz não, então reiniciá-lo não adianta: a configuração está errada. No segundo ninguém responde, então olhe o banco ou a porta. O cliente não recebe nada disso, porque não poderia fazer nada com a informação. Defina de novo o endereço certo antes de continuar.

## Erros comuns

Mudar duas coisas de uma vez: se funcionar, você não sabe por quê. Ler só a última linha do log: procure a primeira que está errada. Confiar só em `/health`: ele está no ar com a senha errada. Não ver falha com a senha errada: alguns PostgreSQL instalados aceitam conexões locais sem conferir a senha, então use a porta 1. Não achar `reason`: `/ready` escreve só o status, então envie também uma requisição que precise do banco.

## Segurança

Investigue com comandos que só leem. Durante uma falha, um `DELETE` ou um `downgrade` digitado com pressa causa mais dano do que a falha. E antes de colar um log em uma issue, leia: `reason` tem o endereço do servidor e o nome do usuário dele.

## Atividade guiada

Chegam três reclamações. Para cada uma, provoque a falha, passe pelas camadas e escreva três linhas: a evidência, a camada e a primeira coisa que você faria. Faça uma previsão antes de olhar.

1. "Ninguém consegue fazer login, e a tela diz que o serviço falhou." Acrescente este texto ao final do endereço certo, inicie o serviço e tente o login. Ele aponta para um esquema que não existe, e os seus dados ficam intactos:

```text
?options=-csearch_path%3Dnowhere
```

2. "Temos 65 cabos, um cliente quer todos, e o sistema diz que não." Com o endereço certo, troque `-change > available` por `-change >= available` em `app/rules.py`. Reinicie e venda tantos cabos quantos `GET /products/CABLE-10/balances` diz que estão disponíveis.
3. "O histórico dos interruptores não abre. O das lâmpadas abre." Na função `page` de `app/catalog.py`, apague ` if len(rows) > limit else None`. Reinicie e leia `GET /products/SWITCH-1/movements` e o de `LAMP-E27`.

Desfaça as mudanças com `git restore app` e compare com a [resposta](../answers/README.pt-BR.md#diagnosticar-uma-falha).

## Resumo

Processo, prontidão, banco, migração, requisição, regra. Uma pergunta para cada, a evidência por escrito, e o código só quando a evidência aponta para ele.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Logs que respondem perguntas](../logs-that-answer-questions/README.pt-BR.md) · [Próxima: De uma issue à correção](../from-issue-to-fix/README.pt-BR.md)
