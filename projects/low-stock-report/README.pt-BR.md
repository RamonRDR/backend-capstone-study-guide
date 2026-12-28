# Low Stock Report

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Responder que produtos precisam ser comprados, com uma consulta e um relatório conferidos à mão.

**Nível:** Junior · **Tempo:** 4-6 horas · **Antes:** [Listas e relatórios](../../modules/m04/lists-and-reports/README.pt-BR.md), [Testar com o PostgreSQL](../../modules/m06/testing-with-postgresql/README.pt-BR.md)

## Contexto

A Marina pediu gráficos, e no M01 ela admitiu que a pergunta por trás deles é "o que eu compro?". Agora ela é precisa: "Toda segunda-feira eu abro a lista de produtos e procuro números pequenos. Mas 5 lâmpadas é um desastre, e 5 escadas é muito. Quero dizer quantas unidades manter de cada produto e ver só os que estão abaixo, com quantas faltam."

Um colega deixou uma primeira consulta, [what-to-buy.sql](../../practice/m09/low-stock-report/start/queries/what-to-buy.sql), com defeitos de propósito. Ela executa sem erro e dá números errados. Em um relatório, esse é o tipo mais perigoso de defeito: alguém compra com ele. Por isso este projeto começa no papel, e o código vem depois.

## Requisitos

1. Antes de qualquer código, complete as duas últimas colunas à mão. As unidades disponíveis são as dos dois depósitos juntos, menos o que está separado e ainda aberto.

| Produto | Norte | Sul | Reservas abertas | Reservas liberadas | Mínimo | Disponível | Faltam |
|---|---:|---:|---|---|---:|---|---|
| `PLUG-3` | 4 | 3 | 2 | | 10 | | |
| `FUSE-16` | nunca | nunca | | | 6 | | |
| `TAPE-5` | 8 | nunca | 2 e 1 | 3 | 5 | | |
| `BULB-9` | 10 | nunca | 4 | | 0 | | |
| `CLAMP-2` | 5 | 5 | 1 e 2 | | 8 | | |

2. Um produto está no relatório quando as unidades disponíveis são **menos** do que o mínimo. Igual já basta. "Nunca" quer dizer que nenhuma movimentação aconteceu ali, e um produto assim também está no relatório quando tem um mínimo.

3. Uma migração depois da `0004` acrescenta `products.minimum`, um número inteiro que nunca é negativo. Os produtos de hoje recebem 0, que quer dizer "sem aviso", e a versão 1.0 ainda consegue cadastrar produtos depois da migração.

4. `PUT /products/{sku}/minimum` recebe `minimum`, de 0 a 1000000, e responde 200 com `sku` e `minimum`. Só um gerente pode usá-lo. Um produto desconhecido recebe 404.

5. `GET /reports/low-stock` responde `items` e `next`, com `after` e `limit` como em `GET /products`, na ordem dos códigos. Cada item tem `sku`, `name`, `available`, `minimum` e `missing`. Qualquer pessoa que fez login pode ler.

6. Conserte `queries/what-to-buy.sql`. Ela dá as mesmas linhas, com as colunas `sku`, `available`, `minimum` e `missing`. O `GET /products` não muda.

7. Os seus testes em `tests/test_low_stock.py` comparam a rota e a consulta com a sua tabela. A suíte inteira passa, depois que você atualizar o `contract.json` e a contagem em `tests/test_access.py`.

## Início

Em um terminal com o ambiente e as duas variáveis do seu Stockhouse, a partir da pasta do guia:

```bash
python practice/exercise.py start m09/low-stock-report ../low-stock-report
cd ../low-stock-report
git init
git add -A
git commit -m "chore: start the project"
```

Para experimentar à mão, dê ao projeto um esquema só dele, como você fez com o `lab` em [Regras no banco](../../modules/m03/rules-in-the-database/README.pt-BR.md), para que as migrações dele nunca cheguem aos dados do seu `my-stockhouse`. No Bash:

```bash
python tools/sql.py "CREATE SCHEMA report"
export STOCKHOUSE_DATABASE_URL="$STOCKHOUSE_DATABASE_URL?options=-csearch_path%3Dreport"
python -m alembic upgrade head
python -m app.seed
```

No PowerShell, a segunda linha é `$env:STOCKHOUSE_DATABASE_URL += "?options=-csearch_path%3Dreport"`. Copie o `call.py` do seu `my-stockhouse` para enviar requisições. Quando quiser verificar o trabalho, volte à pasta do guia:

```bash
cd ../backend-capstone-study-guide
python practice/exercise.py check m09/low-stock-report ../low-stock-report
```

Faça primeiro o requisito 1. Depois escreva a migração, carregue os cinco produtos e execute a consulta do colega. Antes de consertá-la, explique cada número errado no papel.

## O que o verificador vê

Ele cadastra os cinco produtos pela sua API e compara o relatório e a consulta com a tabela certa. Confere as páginas, quem pode mudar o mínimo, os valores recusados, os produtos antigos e uma inserção do jeito da versão 1.0. Depois executa `tests/test_low_stock.py` duas vezes: com o seu trabalho e com a consulta do colega de volta, o que os seus testes precisam perceber.

Ele não vê se você preencheu a tabela antes do código, nem se a mesma soma está escrita em dois lugares de `app/catalog.py`. Também não sabe dizer se a Marina entende a palavra "faltam". Use a rubrica antes de abrir a [solução](solution/README.pt-BR.md).

## Rubrica

| Ponto | 0: falta | 1: com furos | 2: sólido |
|---|---|---|---|
| Números à mão | Foram copiados da saída do código | Foram preenchidos, sem os casos estranhos | Preenchidos antes, e cada número errado do colega está explicado |
| A consulta | Junta as três tabelas e soma | Está certa, e ninguém sabe por quê | Cada tabela é somada sozinha, e um comentário diz por quê |
| Uma definição de "disponível" | Cada lugar tem a sua | O relatório copia a da lista | A lista e o relatório usam a mesma expressão |
| Migração | Só para um banco vazio | Produtos antigos funcionam, e o 1.0 para de gravar | Produtos antigos e a versão anterior funcionam, e isso foi experimentado |

## Extensões

1. A Marina quer o mais urgente primeiro. O que é "urgente": o maior `missing` ou a maior parte do mínimo? O que acontece com o `after`?
2. O total está bom, e o Norte não tem nenhuma, porque todas as unidades estão no Sul. É uma compra? Que outro relatório está escondido aí?
3. Sugira um mínimo a partir das vendas dos últimos 30 dias. O que faria esse número mentir?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Supplier Registry](../supplier-registry/README.pt-BR.md) · [Próximo: Defect from an Issue](../defect-from-an-issue/README.pt-BR.md)
