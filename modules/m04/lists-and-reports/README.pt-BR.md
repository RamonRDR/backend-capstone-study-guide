# Listas e relatórios

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Paginar uma lista que cresce sem repetir nem perder itens

## Pré-requisitos

[Repetição segura](../safe-retries/README.pt-BR.md), com a chave nas três operações, nenhuma pausa no código e todos os testes passando.

## Conceitos

O histórico só cresce, então nenhuma resposta pode conter tudo. Uma página é uma parte da lista com um jeito de pedir a próxima. O jeito comum é contar linhas: "pule 2, me dê 2", que é o `OFFSET` do SQL. Enquanto alguém lê a página um, uma venda acrescenta uma linha no topo. Tudo desce uma posição, e a página dois repete uma linha que já apareceu. Se linhas pudessem sair da lista, algumas se perderiam.

Em vez de uma contagem, guarde uma posição: "me dê 2 depois da movimentação 4". Linhas novas no topo não mudam o que vem depois da 4. A resposta traz `next`, e o cliente o devolve como `after`, sem saber o que significa.

Como o serviço sabe que existe uma próxima página? Ele lê uma linha a mais do que foi pedido. Se a linha extra existe, há mais, e ela não é mostrada. Não é preciso uma segunda consulta para contar tudo.

O preço: ninguém consegue pular para a página 7, a ordem precisa usar algo único, e as linhas que chegam depois que você começou não estão nas suas páginas.

## Exemplos

Primeiro veja o problema em SQL, com uma venda entre duas páginas do histórico da lâmpada. Depois de recomeçar, o `product_id` dela é 1:

```bash
python tools/sql.py tools/start-again.sql
python -m app.seed
python tools/sql.py "SELECT id, change, reason FROM movements WHERE product_id = 1 ORDER BY id DESC LIMIT 2"
python tools/call.py POST /movements sku=LAMP-E27 warehouse=NORTH reason=sale quantity=1
python tools/sql.py "SELECT id, change, reason FROM movements WHERE product_id = 1 ORDER BY id DESC LIMIT 2 OFFSET 2"
python tools/sql.py "SELECT id, change, reason FROM movements WHERE product_id = 1 AND id < 4 ORDER BY id DESC LIMIT 2"
```

O seu `app/catalog.py` faz isso por posição desde [Registrar movimentações](../recording-movements/README.pt-BR.md). Leia de novo os dois pedaços:

```python
def page(rows: list, limit: int, position: str) -> dict:
    """Read one row more than asked: when it exists, there is a next page."""
    items = [dict(row._mapping) for row in rows[:limit]]
    return {"items": items, "next": items[-1][position] if len(rows) > limit else None}

# In list_movements:
        if after is not None:
            query = query.where(Movement.id < after)
        return page(session.execute(query.order_by(Movement.id.desc()).limit(limit + 1)).all(), limit, "id")
```

Depois pergunte ao serviço, com as aspas, porque `&` tem um significado nos dois shells:

```bash
python tools/call.py GET "/products/LAMP-E27/movements?limit=2"
python tools/call.py GET "/products/LAMP-E27/movements?limit=2&after=5"
```

`GET /products` usa a mesma função, na ordem dos códigos. É a lista de que a Marina precisa para decidir o que comprar. Separe 60 cabos e leia:

```bash
python tools/call.py POST /reservations sku=CABLE-10 warehouse=NORTH quantity=60 reference=ORDER-8
python tools/call.py GET /products
```

## Resultados esperados

A primeira página, e depois a segunda por contagem e por posição. Executado no Linux com PostgreSQL 17 em Docker:

```text
id  change  reason
5   -20     sale
4   20      purchase
(2 rows)
id  change  reason
4   20      purchase
3   -3      correction
(2 rows)
id  change  reason
3   -3      correction
2   -12     sale
(2 rows)
```

Por contagem, a compra de 20 aparece duas vezes, e quem somar as páginas chega a um total errado. O serviço responde a venda nova e a movimentação 5 na primeira página, com `"next":5`, e as movimentações 4 e 3 na segunda.

A lista para a Marina, com as linhas separadas aqui para ler melhor:

```text
200 {"items":[
{"sku":"CABLE-10","name":"Cable, 10 metres","quantity":65,"available":5},
{"sku":"LAMP-E27","name":"LED lamp E27","quantity":24,"available":24},
{"sku":"SWITCH-1","name":"Single switch","quantity":0,"available":0}],"next":null}
```

A prateleira está cheia de cabos, e só 5 podem ser vendidos. O interruptor aparece com 0, porque um produto que acabou é justamente o que precisa ser comprado. Esta lista substitui os gráficos que você deixou de fora no M01.

## Erros comuns

Usar a data como posição: as duas movimentações de uma transferência têm a mesma, então uma página que termina entre elas perde a segunda. Uma lista sem limite "porque há poucos produtos": funciona até o dia em que não funciona. Responder um produto desconhecido com uma lista vazia: o cliente acredita que o produto existe e nunca se mexeu.

## Segurança

`limit` vai só até 100 porque quem escolhe é o cliente. Sem um máximo, uma requisição poderia pedir o histórico inteiro e ocupar o banco. O valor de `after` também vem de fora, então vai como parâmetro, como todos os outros.

## Atividade guiada

1. Depois de recomeçar, a lâmpada tem 5 movimentações. Sem executar, escreva quantas requisições um cliente precisa para ler todas com `limit` 2, com 5 e com 6. Quais mudariam se o serviço não lesse a linha extra?
2. Copie `tests/test_catalog.py` do marco. Nas duas listas de `catalog.py`, troque `limit + 1` por `limit`, execute o arquivo, explique o que um cliente perde e desfaça.
3. Envie a lista acima à Marina em duas frases: o que comprar primeiro e o que a lista não diz.
4. Feche o marco. Mude a versão em `app/__init__.py` para `0.3.0`, leve os exemplos do R4, do R5 e do Q2 e as listas para `docs/acceptance.md` e `docs/api.md`, reinicie o serviço e execute:

```bash
python -m pytest -q
python ../backend-capstone-study-guide/practice/check.py 0.3
git diff --no-index --stat ../backend-capstone-study-guide/stockhouse/0.3/app app
```

A partir deste marco, o verificador também grava dados no seu banco: os depósitos `CHECK-A` e `CHECK-B` e um produto `CHECK-...` a cada vez.

Compare com a [resposta](../answers/README.pt-BR.md#listas-e-relatórios). Para saber mais sobre esta técnica, veja [paginação por chave](https://github.com/RamonRDR/sql-study-guide/blob/v1.0.1/modules/m09/keyset-pagination/README.pt-BR.md).

## Resumo

Continue de uma posição, e não de uma contagem, leia uma linha a mais para saber se há uma próxima página e sempre defina um máximo. O seu Stockhouse está agora no marco 0.3: tudo o que a Marina pediu sobre o estoque funciona, e o M05 decide quem pode fazer o quê.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Repetição segura](../safe-retries/README.pt-BR.md)
