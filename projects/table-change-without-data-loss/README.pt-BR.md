# Table Change without Data Loss

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Separar uma coluna em uso em uma tabela nova sem perder dados nem parar a versão anterior.

**Nível:** Mid-level · **Tempo:** 6-9 horas · **Antes:** [Testar migrações](../../modules/m06/testing-migrations/README.pt-BR.md), [Voltar uma versão](../../modules/m07/going-back/README.pt-BR.md)

## Contexto

A Marina quer anotar o dia em que um cliente prometeu vir. Esse dia pertence ao pedido, e o Stockhouse não tem pedidos. Ele tem um texto, `reservations.reference`, que cada pessoa digita do seu jeito: `ORDER-7`, `" order-7 "`, `Order-7`. Antes de o dia existir, o pedido precisa de um lugar próprio.

A loja não para por causa disso. A versão 1.0 continua vendendo enquanto você muda a tabela embaixo dela, e por alguns dias as duas versões podem estar em execução. Em [Mudar uma tabela em uso](../../modules/m03/changing-a-table-in-use/README.pt-BR.md) você deu um nome novo a uma coluna, com uma versão no meio que gravava as duas. Desta vez não há versão no meio: o 1.0 não pode ser mudado, e a sua versão nova não conhece a coluna antiga. Quem entende os dois lados precisa ser o banco.

## Requisitos

1. Dois textos são o mesmo pedido quando são iguais sem os espaços em volta e em letras maiúsculas. Um texto que fica sem nada pertence ao pedido `NO-NUMBER`. Qualquer outro texto é mantido, mesmo que não seja um número.

2. A migração `0005` cria `orders`, com `id` e um `number` único, e acrescenta `reservations.order_id`, que ainda pode ficar vazia. Toda reserva antiga recebe o seu pedido. Nada do que a versão 1.0 lê muda, nem um espaço.

3. Depois da `0005`, a versão 1.0 ainda insere, lê e fecha reservas com o SQL dela. A versão nova vê o pedido certo no que o 1.0 grava, e o 1.0 encontra o número em `reference` no que a versão nova grava.

4. Na API, nada muda para os clientes. O campo continua se chamando `reference`, e a versão nova responde com o número do pedido.

5. As duas versões podem usar o mesmo pedido novo no mesmo momento. Ele existe uma vez, e ninguém recebe um erro.

6. A migração `0006` remove `reservations.reference` e torna `order_id` obrigatória. Se alguma reserva não tem pedido, ou tem um pedido que não é o do texto dela, a migração recusa, diz quantas são e deixa tudo como estava. O mesmo código da versão nova funciona antes e depois dela.

7. Cada passo tem volta. Da `0006` para a `0005`, a versão 1.0 volta a funcionar, com o número do pedido em `reference`. Da `0005` para a `0004`, cada texto está como foi digitado.

8. Em `docs/delivery.md`, escreva o plano em ordem: que comando, que versão está em execução, o que prova que você pode continuar e até quando dá para voltar.

## Início

Em um terminal com o ambiente e as duas variáveis do seu Stockhouse, a partir da pasta do guia:

```bash
python practice/exercise.py start m09/table-change-without-data-loss ../table-change-without-data-loss
cd ../table-change-without-data-loss
git init
git add -A
git commit -m "chore: start the project"
```

Para experimentar à mão, dê ao projeto um esquema só dele, como você fez com o `lab` em [Regras no banco](../../modules/m03/rules-in-the-database/README.pt-BR.md), para que as migrações dele nunca cheguem aos dados do seu `my-stockhouse`. No Bash:

```bash
python tools/sql.py "CREATE SCHEMA orders"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dorders"
python -m alembic upgrade 0004
python -m app.seed
```

No PowerShell, a segunda linha é `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dorders"`. Copie o `call.py` do seu `my-stockhouse` para enviar requisições. Quando quiser verificar o trabalho, volte à pasta do guia:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/table-change-without-data-loss ../table-change-without-data-loss
```

A pasta tem sete reservas inventadas, digitadas como as pessoas digitam, em [strange-reservations.sql](../../practice/m09/table-change-without-data-loss/start/strange-reservations.sql). Carregue-as antes de escrever a primeira migração e preveja que pedidos precisam existir:

```bash
python tools/sql.py strange-reservations.sql
```

Para deixar o banco traduzir, leia sobre [gatilhos em PL/pgSQL](https://www.postgresql.org/docs/17/plpgsql-trigger.html). Você só precisa de um pequeno, `BEFORE INSERT`, que preenche a coluna que está vazia.

## O que o verificador vê

Ele começa da `0004` com as sete reservas, sobe um passo de cada vez e, entre os passos, faz o papel da versão 1.0 com o mesmo SQL que o 1.0 envia. Estraga duas ligações e espera que o último passo recuse. Volta de cada passo. Depois executa os testes do estoque e os das migrações.

Ele não vê o seu plano, quanto tempo a tabela fica fechada com o seu número real de linhas, nem se a `0006` pode ser executada por acidente no primeiro dia. Esse último é o erro mais caro deste projeto. Pense nele antes de abrir a [solução](solution/README.pt-BR.md).

## Rubrica

| Ponto | 0: falta | 1: com furos | 2: sólido |
|---|---|---|---|
| Duas versões | A loja para por causa da mudança | O 1.0 grava, e a versão nova vê depois | Cada versão vê na hora o que a outra grava |
| Dados estranhos | Descobertos durante a entrega | Limpos por uma regra que ninguém escreveu | Contados antes, com uma regra que a Marina aceitou |
| Remoção | Confia na cópia | Procura ligações vazias | Compara cada ligação com o texto, com a tabela fechada |
| Plano | "Executar as migrações" | Passos em ordem, sem uma prova entre eles | Cada passo tem a sua prova, a sua volta e o que se perde |

## Extensões

1. A tabela tem 80 milhões de linhas, e um `UPDATE` só a fecharia por muito tempo. Como você muda a `0005`?
2. Agora acrescente o dia que a Marina pediu. Que operação o recebe, e o que acontece com `NO-NUMBER`?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Repeatable CSV Import](../repeatable-csv-import/README.pt-BR.md) · [Próximo: Inherited Service Rescue](../inherited-service-rescue/README.pt-BR.md)
