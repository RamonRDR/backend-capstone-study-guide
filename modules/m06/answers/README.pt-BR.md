# M06: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Um plano de testes por risco

1. Uma ordem possível, com o estado do 0.4:

| Risco | Nível | Hoje |
|---|---|---|
| Duas vendas passam pelas mesmas unidades | Requisições simultâneas | `test_stock.py`, com um pouco de sorte |
| Uma regra aceita o que deveria recusar | A regra sozinha | `test_rules.py` |
| Uma migração perde ou altera linhas antigas | Migrações com dados | Ninguém: `test_database.py` só migra tabelas vazias |
| Uma operação aberta, ou um papel que faz demais | Pela API, para cada operação | `test_access.py` |
| Um programa que usa a API para de funcionar | O contrato sozinho, comparado com o antigo | Ninguém |
| Uma lista repete ou perde linhas | Pela API | `test_catalog.py` |

O contrato é um nível que a primeira tabela não tinha. Ele não precisa de banco nem de requisição, porque o FastAPI o escreve a partir do código. Os dois "ninguém" viram aulas deste módulo.

2. O marco deixa de fora a velocidade com muitas pessoas, porque ninguém pediu um número; o PostgreSQL, o FastAPI e o scrypt, que têm os próprios testes; e a rede entre a loja e o serviço.

Um bom plano tem uma ordem que você consegue defender com um prejuízo, um nível com motivo, pelo menos um "ninguém" honesto e uma parte deixada de fora de propósito. A página completa está em `stockhouse/0.5/docs/testing.md`.

[Voltar para a aula](../a-test-plan-by-risk/README.pt-BR.md)

## Testar as regras

1. Quando tudo está separado, tudo pode ser vendido de novo. Em Python, `0 or balance` dá `balance`, então uma quantidade disponível de zero vira a prateleira inteira. A tabela só tinha zero disponível com a prateleira vazia, em que o resultado é o mesmo, e em uma compra, que nunca é recusada.

2. North tem 25 lâmpadas, todas separadas, e alguém quer uma: `(25, 25, -1, 0)`. O laço parou em um saldo de 1, o que é correto e diz pouco. Este exemplo pode ir para `docs/acceptance.md`.

```text
FAILED tests/test_rules.py::test_the_refusal_says_how_many_are_available[25-25--1-0]
1 failed, 19 passed in 0.04s
```

Os arquivos do marco não têm esse caso, então daqui em diante a sua suíte tem um teste a mais que eles.

3. A primeira mudança falha em três lugares: no laço, em 10 de 25 com 20 separadas e no seu caso novo. Nos outros nada está separado, e os dois números são iguais. A segunda não falha em lugar nenhum, nem em 35.216 casos, e não falta teste: unidades que chegam nunca passam do disponível, porque esse número nunca fica abaixo de zero. As duas versões fazem o mesmo. A condição está ali para quem lê e para deixar uma compra entrar se um dia um defeito deixar o disponível abaixo de zero.

4. As duas respostas são boas. O marco mantém só a tabela, porque a regra é curta e o caso que o laço achou agora é um exemplo. Se a regra crescer, com um estoque mínimo, por exemplo, o laço merece o lugar. Este guia apaga `test_lab.py` aqui.

[Voltar para a aula](../testing-the-rules/README.pt-BR.md)

## Testar com o PostgreSQL

1. Dois testes falham, os dois sobre o cabeçalho `Idempotency-Key`. A chave `till-1-0042` ficou de um teste anterior, então o serviço dá a resposta guardada ou recusa a requisição. Sozinho, o mesmo teste passa. Um teste cujo resultado depende dos vizinhos é o sinal de um estado que vaza.

```text
FAILED tests/test_stock.py::test_a_repeated_request_changes_the_stock_once - ...
FAILED tests/test_stock.py::test_a_key_belongs_to_one_request - AssertionErro...
```

2. Todo teste que usa o banco para com um erro, porque `movements` aponta para `products`. O PostgreSQL só esvazia uma tabela para a qual outras apontam quando elas estão no mesmo comando:

```text
DETAIL:  Table "movements" references "products".
HINT:  Truncate table "movements" at the same time, or use TRUNCATE ... CASCADE.
```

Então uma tabela esquecida com chave estrangeira faz barulho, e uma sem ela, como `request_keys`, fica em silêncio. Não siga a dica do `CASCADE`: ele esconderia que a lista está incompleta.

3. Tudo passa, e é uma boa notícia: nenhum teste depende do número de uma linha. A opção fica porque assim os números de uma falha são iguais em toda execução e mais fáceis de comparar.

4. Em uma tentativa aqui, uma execução passou e a outra terminou com `44 passed, 105 errors`, porque a segunda apagou o esquema da primeira. Os seus números serão outros. Com um esquema para cada execução, as duas passaram. A última aula deste módulo usa isso.

5. Uma boa página tem os tempos medidos, a opção que desfaz uma transação com o motivo da recusa e uma consequência incômoda. A do marco diz que uma tabela nova precisa estar nos modelos, ou ninguém a limpa.

[Voltar para a aula](../testing-with-postgresql/README.pt-BR.md)

## Testar o contrato

1. Quatro mudanças que quebram, e os dois testes falham. Uma linha do código alcançou três operações:

```text
POST /movements: the maximum of quantity is now 100000.0
POST /movements: the minimum of quantity is now -100000.0
POST /reservations: the maximum of quantity is now 100000.0
POST /transfers: the maximum of quantity is now 100000.0
4 breaking change(s).
```

2. `0 breaking change(s).`, e só `test_the_promise_is_up_to_date` falha. A mudança é compatível.
3. O mesmo resultado, mas merece uma dúvida. Um cliente que tem uma cor para cada um dos três estados recebe um que não conhece. Se o contrato pede aos clientes que aceitem estados desconhecidos, é compatível. Se não, quebra alguém.
4. Também `0 breaking change(s).`, e esta é a pior das quatro. O campo e o tipo são os mesmos, e um token de 60 minutos parece um de 60 segundos. A ferramenta compara formas, e esta é uma mudança de significado.

Aceite a 2 com um `save`. Na 1, primeiro pergunte quem envia mais de 100.000 unidades e, se a resposta for "ninguém", anuncie no changelog. Na 3, escreva a regra no contrato antes de o estado aparecer. Recuse a 4: um campo novo, `expires_in_minutes`, diz o mesmo sem mudar o antigo.

É por isso que o segundo teste existe. Ele falha nas quatro, então nas quatro uma pessoa precisa olhar a diferença de `contract.json` antes de dizer sim.

[Voltar para a aula](../testing-the-contract/README.pt-BR.md)

## Testar pedidos simultâneos

1. A reserva é diferente:

```text
E       assert (201, None) == (409, 5)
E       assert (201, None) == (409, 5)
E       AssertionError: nobody waited for the lock
```

Uma venda e uma transferência leem o 25 antigo, decidem que 10 podem sair e então param no próprio `UPDATE`, porque o primeiro vendedor segura a linha. Alguém fica bloqueado, mas tarde demais: a decisão já foi tomada, e a resposta é 201. Uma reserva não muda o saldo, então sem o bloqueio ela nunca espera por ninguém.

2. Passa nos dois casos, cinco vezes em cinco aqui. O primeiro vendedor terminou antes de o segundo ler qualquer coisa, então os dois nunca se encontraram. O teste parece igual, tem o mesmo nome e não prova nada. Este é o verde mais perigoso.

3. Os três casos falham com `nobody waited for the lock`, embora alguém esteja esperando. Dentro de uma transação, o PostgreSQL coleta as informações das sessões na primeira pergunta e as repete até o fim. O teste perguntou cedo demais, recebeu zero e leu o mesmo zero por 5 segundos. O manual descreve isso em [como ver as estatísticas](https://www.postgresql.org/docs/17/monitoring-stats.html). `pg_locks` é lido de novo a cada vez. Esse erro aconteceu mesmo, na escrita do marco 0.5. Escreva um comentário sobre ele acima da sua consulta, como o marco faz.

[Voltar para a aula](../testing-simultaneous-requests/README.pt-BR.md)

## Testar migrações

1. Um teste falha, o que começa na 0002:

```text
E             Right contains one more item: (3, -3, 'correction')
FAILED tests/test_migrations.py::test_the_data_of_an_older_version_survives[0002]
```

No caso da 0003, as linhas entraram depois que essa migração já tinha sido executada, então o `DELETE` dela nunca as viu. Cada passo que toca em dados precisa de um teste que comece **antes** dele. A suíte do 0.4 não tem um teste assim: com a mesma linha plantada, os 150 testes dela passaram aqui.

2. Um teste falha, com `DID NOT RAISE IntegrityError`: `test_going_back_stops_when_it_would_lose_a_transfer`. A defesa seria "o downgrade precisa funcionar sempre". Mas aí ele remove linhas do histórico, e os saldos não mudam junto, então os dois discordam. Um caminho de volta que para dá a uma pessoa o tempo de decidir. Quando uma versão realmente não pode voltar é assunto do M07.

3. Quatro dos seis falham. Os dois que começam em uma versão antiga param com a mensagem que o banco da Marina daria:

```text
column "unit" of relation "products" contains null values
```

O teste que mantém o histórico na volta falha porque as linhas antigas dele não têm `unit`. A comparação com os modelos falha por outro motivo: ninguém acrescentou a coluna a `app/models.py`. Essa ficaria quieta assim que você fizesse isso, e as outras três continuariam certas. O jeito de acrescentar uma coluna assim em passos está em [Mudar uma tabela em uso](../../m03/changing-a-table-in-use/README.pt-BR.md).

[Voltar para a aula](../testing-migrations/README.pt-BR.md)

## Avaliar a suíte

1. O teste separa 20 das 25 lâmpadas. Sem o bloqueio, uma segunda entrega também encontra o estado "open" e tenta tirar mais 20. Restam só 5, então a regra do **estoque** a recusa com 409, o mesmo status que o teste espera de uma reserva fechada. A resposta certa veio pelo motivo errado. Com 5 lâmpadas, a prateleira tem o bastante para mais entregas, e só o estado consegue impedi-las:

```python
def test_a_reservation_is_delivered_once_by_twenty_requests(shop):
    number = set_aside(shop, 5).json()["id"]
    codes = together(20, lambda _: shop.post(f"/reservations/{number}/deliver").status_code)
    assert (codes.count(200), codes.count(409)) == (1, 19) and units(shop)[0] == (20, 20)
```

Este teste ainda depende da sorte: as requisições precisam se encontrar. Quando plantamos o defeito vinte vezes, ele escapou quatro. O arquivo que você copia no item 3 tira a sorte: o teste faz a primeira das vinte entregas, segura a linha e só a libera quando outra espera.

2. O teste do marco. Depois de cada ação, a quantidade disponível precisa ser igual ao saldo:

```python
def test_closed_reservations_do_not_reduce_what_is_available(shop):
    for action in ("release", "deliver"):
        number = shop.post("/reservations", json={
            "sku": "CABLE-10", "warehouse": "NORTH", "quantity": 5, "reference": "ORDER-7"}).json()["id"]
        shop.post(f"/reservations/{number}/{action}")
    first = shop.get("/products").json()["items"][0]
    assert (first["quantity"], first["available"]) == (60, 60)
```

Os cabos começam com 65: os primeiros 5 voltam, e os 5 seguintes saem.

3. `test_the_promise_is_up_to_date` falha, porque a versão faz parte do contrato. `python tools/contract.py` não mostra nenhuma mudança que quebra, então `python tools/contract.py save` está certo. Depois, aqui:

```text
176 passed in 16.79s
12 of 12 defects caught.
Milestone 0.5, database running: 0 problem(s).
```

A comparação cita `test_rules.py`, com o seu caso das 25 lâmpadas todas separadas, qualquer outro teste que você escreveu e manteve, e talvez pastas `__pycache__`.

4. Unidades separadas em North bloqueariam vendas em South. A Marina veria caixas na prateleira de South e um serviço dizendo que nenhuma está disponível. A linha nova da lista, depois de uma vírgula:

```json
{"name": "units set aside in North block South", "file": "app/stock.py", "old": "product_id=product, warehouse_id=warehouse, state=rules.OPEN", "new": "product_id=product, state=rules.OPEN"}
```

```text
MISSED  units set aside in North block South
0 of 1 defects caught.
```

O juiz mostra que ele escapa, mesmo com a suíte pronta: todos os testes de reserva usam só North. Um teste possível, em `tests/test_stock.py`:

```python
def test_units_set_aside_in_north_do_not_block_south(shop):
    assert move(shop, 10).status_code == 201  # 15 in North and 10 in South
    assert set_aside(shop, 15).status_code == 201  # everything in North
    body = {"sku": "LAMP-E27", "warehouse": "SOUTH", "reason": "sale", "quantity": 10}
    assert shop.post("/movements", json=body).status_code == 201
    assert units(shop) == [(15, 0), (0, 0)]
```

Agora `python tools/judge.py "block South"` diz `caught`. Os arquivos do marco ficam em doze, e a sua suíte vê mais que a nossa. Deixe assim.

[Voltar para a aula](../judging-the-suite/README.pt-BR.md)
