# Desafios: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## 1. O mesmo código duas vezes

[`app/catalog.py`](../../practice/m11/the-same-code-twice/answer/app/catalog.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """Products and warehouses: record them, find them and list them."""
 from sqlalchemy import Engine, func, select
@@ -35,7 +34,7 @@
 def add_warehouse(engine: Engine, code: str, name: str) -> dict:
     with transaction(engine) as session:
-        if session.scalar(select(Warehouse.id).where(Warehouse.name == name)):
+        new = insert(Warehouse).values(code=code, name=name).on_conflict_do_nothing(index_elements=["code"])
+        if session.scalar(new.returning(Warehouse.id)) is None:
             raise AlreadyExists(f"There is already a warehouse {code}.")
-        session.execute(insert(Warehouse).values(code=code, name=name))
     return {"code": code, "name": name}
 
```

A função perguntava pelo nome, e a tabela protege o código. Por isso um código repetido passava pela pergunta, encontrava a restrição única e virava um 500, e um nome repetido era recusado sem motivo. Você percebe isso ao comparar o que a função pergunta com o que a tabela promete. O conserto deixa o banco decidir: `ON CONFLICT DO NOTHING` insere ou não devolve linha, e nenhuma linha quer dizer que o código já estava em uso.

Perguntar primeiro pelo código e inserir depois também passa no verificador, porque os testes dele mandam uma requisição por vez. Com duas requisições iguais juntas, as duas não encontrariam nada, e a segunda falharia de novo com 500. O verificador não vê essa diferença, e quem revisa deveria ver. Uma atualização no lugar da recusa é pior: a segunda pessoa mudaria o nome do depósito da primeira sem saber.

## 2. O que parou de vender

[`queries/what-stopped-selling.sql`](../../practice/m11/what-stopped-selling/answer/queries/what-stopped-selling.sql)

```diff
@@ -1,10 +1,16 @@
--- This query has defects on purpose. It belongs to a challenge.
 -- Which products have units, and no sale since November 25, 2026? One line for each product.
-SELECT p.sku, sum(b.quantity) AS quantity, to_char(max(m.created_at) AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS last_sale
+SELECT p.sku, b.quantity, to_char(s.latest AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS last_sale
 FROM products AS p
-JOIN balances AS b ON b.product_id = p.id
-JOIN movements AS m ON m.product_id = p.id
-WHERE m.reason = 'sale' AND m.created_at < '2026-11-25T00:00:00Z'
-GROUP BY p.sku
-HAVING sum(b.quantity) > 0
-ORDER BY last_sale, p.sku;
+JOIN (
+    SELECT product_id, sum(quantity) AS quantity
+    FROM balances
+    GROUP BY product_id
+) AS b ON b.product_id = p.id
+LEFT JOIN (
+    SELECT product_id, max(created_at) AS latest
+    FROM movements
+    WHERE reason = 'sale'
+    GROUP BY product_id
+) AS s ON s.product_id = p.id
+WHERE b.quantity > 0 AND (s.latest IS NULL OR s.latest < '2026-11-25T00:00:00Z')
+ORDER BY s.latest NULLS FIRST, p.sku;
```

Havia três erros. A consulta juntava diretamente os saldos e as vendas de um produto, e cada saldo era contado uma vez para cada venda: 25 lâmpadas e duas vendas davam 50. A data no `WHERE` tirava as vendas recentes antes da pergunta "qual foi a última?", e um produto vendido ontem parecia esquecido por causa de uma venda antiga. E um `JOIN` comum perdia os produtos sem nenhuma venda, que são os melhores candidatos para a promoção.

O conserto soma cada lado sozinho, em uma subconsulta própria, e só então junta os dois, com um `LEFT JOIN` para as vendas. Você percebe os três quando conta à mão um produto com duas vendas, um com uma venda antiga e outra recente, e um que nunca foi vendido. O verificador não vê que a data está fixa dentro da consulta. Para um relatório de todo mês, ela deveria virar um parâmetro.

## 3. A prateleira com limite

[`app/errors.py`](../../practice/m11/the-shelf-with-a-limit/answer/app/errors.py)

```diff
@@ -1,3 +1,2 @@
-# This file has parts missing on purpose. It belongs to a challenge.
 """Every refusal has the same format, application/problem+json, also the ones that the framework creates."""
 import logging
@@ -18,4 +17,5 @@
     rules.AlreadyExists: ("already-exists", 409, "It already exists"),
     rules.NotEnoughUnits: ("not-enough-units", 409, "Not enough units"),
+    rules.TooManyUnits: ("too-many-units", 409, "Too many units"),
     rules.ReservationClosed: ("reservation-closed", 409, "The reservation is closed"),
     rules.KeyReused: ("key-reused", 422, "The key belongs to another request"),
```

[`app/rules.py`](../../practice/m11/the-shelf-with-a-limit/answer/app/rules.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """The rules of the stock, without HTTP and without a database, so that each one can be tested alone."""
 
@@ -85,5 +84,5 @@
     if change < 0 and -change > available:
         raise NotEnoughUnits(f"{available} units of {sku} are available in {warehouse}.", available=available)
-    if change > MOST_UNITS:
+    if balance + change > MOST_UNITS:
         raise TooManyUnits(f"{warehouse} may hold {MOST_UNITS} units of {sku}.", limit=MOST_UNITS)
     return balance + change
```

A regra comparava o número errado. Ela olhava para as unidades que entram, e uma requisição nunca traz mais de um milhão, então a condição nunca era verdadeira. O que precisa caber é o saldo depois da mudança. Um teste na beira mostra isso: 10 lugares livres, comprar 11. O segundo buraco era silencioso: a recusa nova não tinha linha na tabela de problemas, então a primeira compra recusada viraria um 500, exatamente o que o trabalho queria tirar.

A regra mora em `balance_after`, e por isso compras, correções e transferências a recebem juntas, e a transação desfaz a origem de uma transferência recusada. O status é 409 porque a requisição está bem escrita e não cabe no estoque de agora. O verificador não vê se `docs/api.md` cita o tipo novo, nem se o banco recusa o número por conta própria. Um cliente precisa do primeiro antes da entrega.

## 4. Testes que não percebem nada

[`tests/test_transfers.py`](../../practice/m11/tests-that-notice-nothing/answer/tests/test_transfers.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose: its tests pass, and notice almost nothing. It belongs to a challenge.
 """Units that go from one warehouse to another. North starts with 25 lamps, and South with none."""
 
@@ -12,24 +11,22 @@
 
 def test_both_warehouses_change(shop):
-    before = lamps(shop)
     move(shop, 10)
-    assert lamps(shop) != before
+    assert lamps(shop) == [15, 10]
 
 
 def test_the_answer_has_the_two_balances(shop):
     answer = move(shop, 10).json()
-    assert "origin_balance" in answer and "destination_balance" in answer
+    assert (answer["origin_balance"], answer["destination_balance"]) == (15, 10)
 
 
 def test_the_history_says_that_it_was_a_transfer(shop):
     move(shop, 10)
-    for line in shop.get("/products/LAMP-E27/movements").json()["items"]:
-        if line["reason"] == "transfer":
-            assert line["change"] != 0
+    newest = shop.get("/products/LAMP-E27/movements", params={"limit": 2}).json()["items"]
+    assert sorted((line["warehouse"], line["change"], line["reason"]) for line in newest) == [
+        ("NORTH", -10, "transfer"), ("SOUTH", 10, "transfer")]
 
 
 def test_the_same_warehouse_is_refused(shop):
-    try:
-        assert move(shop, 10, "NORTH", "NORTH").status_code == 422
-    except AssertionError:
-        print("the same warehouse was accepted")
+    answer = move(shop, 10, "NORTH", "NORTH")
+    assert (answer.status_code, answer.json()["type"]) == (422, "/problems/invalid-request")
+    assert lamps(shop) == [25, 0]
```

Cada teste tinha um jeito diferente de não ver nada. "Alguma coisa mudou" é verdade para o resultado certo e também para a maioria dos errados. Perguntar se um campo existe não diz nada sobre o valor dele. Um laço com uma condição dentro passa quando nenhuma linha atende à condição, e um histórico sem nenhuma transferência ficava verde. E o último teste capturava a própria falha e só mostrava uma mensagem.

O conserto compara com números contados à mão: 25 e 0 viram 15 e 10. A quantidade 10 é uma boa escolha, porque os dois saldos ficam diferentes, e uma troca pode ser vista. Você percebe testes assim quebrando o serviço de propósito e executando os testes, e não lendo que eles passaram. O verificador conhece só quatro defeitos. Ele não diz que a suíte está completa: nada aqui tenta uma transferência recusada que já mudou um dos lados.

## 5. O histórico de um depósito

[`app/catalog.py`](../../practice/m11/the-history-of-one-warehouse/answer/app/catalog.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """Products and warehouses: record them, find them and list them."""
 from sqlalchemy import Engine, func, select
@@ -88,6 +87,5 @@
         if after is not None:
             query = query.where(Movement.id < after)
-        result = page(session.execute(query.order_by(Movement.id.desc()).limit(limit + 1)).all(), limit, "id")
-    if warehouse is not None:
-        result["items"] = [line for line in result["items"] if line["warehouse"] == warehouse]
-    return result
+        if warehouse is not None:
+            query = query.where(Movement.warehouse_id == warehouse_id(session, warehouse))
+        return page(session.execute(query.order_by(Movement.id.desc()).limit(limit + 1)).all(), limit, "id")
```

[`app/routes.py`](../../practice/m11/the-history-of-one-warehouse/answer/app/routes.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """The operations of docs/api.md. A route reads the request, calls one function and gives its answer."""
 from typing import Annotated, Any
@@ -96,5 +95,5 @@
              responses=refusals(404, 422))
 def list_movements(sku: SkuInPath, database: Database, person: Someone, after: After = None, limit: Limit = 50,
-                   warehouse: str | None = None) -> dict:
+                   warehouse: schemas.Code | None = None) -> dict:
     """The newest first. Send the value of "next" as "after" to receive the next page."""
     return catalog.list_movements(database, person.role, sku, after, limit, warehouse)
```

[`contract.json`](../../practice/m11/the-history-of-one-warehouse/answer/contract.json)

```diff
@@ -1693,4 +1693,25 @@
               "type": "integer"
             }
+          },
+          {
+            "in": "query",
+            "name": "warehouse",
+            "required": false,
+            "schema": {
+              "anyOf": [
+                {
+                  "examples": [
+                    "NORTH"
+                  ],
+                  "maxLength": 20,
+                  "pattern": "^[A-Z0-9]+(-[A-Z0-9]+)*$",
+                  "type": "string"
+                },
+                {
+                  "type": "null"
+                }
+              ],
+              "title": "Warehouse"
+            }
           }
         ],
```

O filtro rodava em Python, depois que o banco já tinha cortado a página. As duas movimentações mais novas da lâmpada são do South, então a primeira página do North com limite 2 não tinha nada, e `next` ainda apontava para mais. Nenhuma linha se perdia para um cliente que segue todas as páginas, e por isso parecia certo em uma máquina com poucas linhas. A condição pertence à consulta, antes do `LIMIT`, para que a página e a linha extra sejam contadas entre as linhas certas.

A função `warehouse_id` ainda dá o 404 de graça, enquanto uma comparação com o texto do código transformaria um erro de digitação em uma lista vazia. O tipo `schemas.Code` dá o 422. O verificador não mede nada: em uma tabela grande, um depósito com poucas movimentações faz o PostgreSQL ler muitas linhas dos outros. Meça antes de criar um índice com `warehouse_id`.

## 6. A senha esquecida

[`app/users.py`](../../practice/m11/the-forgotten-password/answer/app/users.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """Add or disable a person, or give a new password. There is no route for this, so that nobody can do it from the network.
 
@@ -23,9 +22,13 @@
 
 
+def check_password(password: str) -> None:
+    if len(password) < SHORTEST:
+        raise SystemExit(f"The password needs at least {SHORTEST} characters.")
+
+
 def add(engine: Engine, username: str, role: str, password: str) -> None:
     if len(username) > LONGEST_NAME or not re.fullmatch(USERNAME, username):
         raise SystemExit(f"A name has small letters and numbers, with . or - between them, up to {LONGEST_NAME}.")
-    if len(password) < SHORTEST:
-        raise SystemExit(f"The password needs at least {SHORTEST} characters.")
+    check_password(password)
     with transaction(engine) as session:
         new = insert(User).values(username=username, role=role, password=hash_password(password)).on_conflict_do_nothing()
@@ -44,7 +47,12 @@
 
 def change_password(engine: Engine, username: str, password: str) -> None:
-    """Whoever forgot the password can enter again."""
+    """The old password stops, and so does whoever entered with it. A disabled person stays disabled."""
+    check_password(password)
+    hashed = hash_password(password)  # this is slow, and must not hold a connection
     with transaction(engine) as session:
-        session.execute(update(User).where(User.username == username).values(password=hash_password(password), active=True))
+        found = session.scalar(update(User).where(User.username == username).values(password=hashed).returning(User.id))
+        if found is None:
+            raise SystemExit(f"Nobody has the name {username}.")
+        session.execute(delete(Token).where(Token.user_id == found))  # every open session of this person
 
 
```

O caminho feliz funcionava, e os quatro buracos estavam em volta dele. Os tokens ficavam abertos, então quem tinha entrado com a senha roubada continuava dentro por até uma hora, justamente o caso em que a mudança mais importa. `active=True` trazia de volta alguém que saiu da loja. Um nome desconhecido não mudava nenhuma linha, e o comando ainda respondia "Done.". E o mínimo de 12 caracteres existia só no `add`, então uma segunda porta tinha uma fechadura mais fraca.

Você percebe isso perguntando o que mais é verdade sobre uma pessoa além da senha. O hash novo e o fim dos tokens ficam em uma transação, e não existe um momento só com a metade. O verificador não vê quem executa o comando nem como a senha nova chega a Ana: hoje uma pessoa sabe a senha de outra. Também não fica registro da mudança, e uma loja de verdade pediria um.

## 7. A segunda entrega

[`app/stock.py`](../../practice/m11/the-second-delivery/answer/app/stock.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
 from collections.abc import Callable
@@ -122,9 +121,10 @@
 
 def close_reservation(engine: Engine, person: Person, number: int, state: str) -> dict:
-    """Release or deliver. The same request again receives the same answer."""
+    """Release or deliver. The first request finds it open and does the work. The same one again only reads the result."""
     with transaction(engine) as session:
-        found = read_reservation(session, number)
-        if found["state"] != state:
-            rules.check_open(found["state"])
+        found = read_reservation(session, number, lock=True)
+        if found["state"] == state:
+            return found
+        rules.check_open(found["state"])
         session.execute(update(Reservation).where(Reservation.id == number).values(state=state, closed_by=person.id))
         if state == rules.DELIVERED:
```

A mudança pulava a conferência do estado e depois fazia o trabalho inteiro de novo: outra venda, e a última pessoa assinava como quem fechou. Ela também lia a reserva sem a trava, e duas requisições podiam vê-la aberta. O estado é o que torna esta operação repetível. Quando ele já diz o que o cliente pediu, não resta nada a fazer além de responder, antes de qualquer escrita. A trava vem primeiro, porque a resposta de uma requisição que esperou precisa usar o estado novo.

Nenhuma chave de idempotência é necessária: a reserva tem um número, e só pode terminar uma vez. Uma venda é diferente, porque duas vendas iguais podem ser as duas reais. O verificador não lê `docs/api.md`, que ainda promete um 409 na segunda vez. Ele também não decide a pergunta difícil: uma segunda pessoa que aperta "entregar" por engano agora vê um sucesso, e só o `state` e o histórico contam a verdade.

## 8. Contando a prateleira

[`app/rules.py`](../../practice/m11/counting-the-shelf/answer/app/rules.py)

```diff
@@ -32,4 +32,8 @@
 
 class NotEnoughUnits(Refusal):
+    pass
+
+
+class BalanceChanged(Refusal):
     pass
 
@@ -82,4 +86,13 @@
 
 
+def change_of_count(balance: int, seen: int, counted: int) -> int:
+    """When the number on the screen is old, only a new count can say what is really missing."""
+    if counted < 0:
+        raise InvalidRequest("counted", "A shelf cannot have less than 0 units.")
+    if balance != seen:
+        raise BalanceChanged(f"The balance is now {balance}. Count again.", balance=balance)
+    return counted - balance
+
+
 def check_transfer(origin: str, destination: str, quantity: int) -> None:
     check_units(quantity)
```

[`app/stock.py`](../../practice/m11/counting-the-shelf/answer/app/stock.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
 from collections.abc import Callable
@@ -71,10 +70,11 @@
 def record_count(engine: Engine, person: Person, sku: str, warehouse: str, counted: int, seen: int) -> dict:
     """Someone counted the shelf. "seen" is the balance that was on the screen when the count began."""
+    rules.check_reason(person.role, rules.CORRECTION)
     with transaction(engine) as session:
-        place = {"product_id": product_id(session, sku), "warehouse_id": warehouse_id(session, warehouse)}
-        balance = session.scalar(select(Balance.quantity).filter_by(**place)) or 0
-        session.execute(update(Balance).filter_by(**place).values(quantity=counted))
-        session.execute(insert(Movement).values(**place, change=counted - balance, reason=rules.CORRECTION, user_id=person.id))
-    return {"sku": sku, "warehouse": warehouse, "change": counted - balance, "balance": counted}
+        balance = locked_balance(session, product_id(session, sku), warehouse_id(session, warehouse))
+        change = rules.change_of_count(balance, seen, counted)
+        if change:
+            change_balance(session, person, sku, warehouse, change, rules.CORRECTION)
+    return {"sku": sku, "warehouse": warehouse, "change": change, "balance": counted}
 
 
```

A função antiga escrevia o número contado por cima do que estivesse lá. Se 5 lâmpadas fossem vendidas durante a contagem, o saldo voltava para um número de antes da venda. O número `seen` é uma conferência otimista: ninguém segura uma trava enquanto Marina anda, e o serviço só pergunta no fim se o mundo ainda é o mesmo. Essa comparação precisa de uma trava própria, curta. Sem ela, a venda pode terminar entre a comparação e a escrita, e o teste com uma venda no meio encontra exatamente isso.

Aplicar a diferença ao saldo novo parece mais gentil, e é um palpite: o serviço não tem como saber se as 5 lâmpadas saíram da prateleira antes ou depois de serem contadas. O verificador não vê uma venda e uma compra que devolvem o saldo ao mesmo número. Um número de versão para cada saldo perceberia isso, ao custo de uma coluna nova.

## 9. Um pedido com muitas linhas

[`app/stock.py`](../../practice/m11/an-order-with-many-lines/answer/app/stock.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
 from collections.abc import Callable
@@ -85,10 +84,21 @@
 
 def sell_order(engine: Engine, person: Person, warehouse: str, lines: list[dict], key: str | None = None) -> dict:
-    """Sell every line of an order. Each line has "sku" and "quantity"."""
-    sold = []
+    """Sell every line of an order, or none. Each line has "sku" and "quantity"."""
+    if not lines:
+        raise rules.InvalidRequest("lines", "An order needs at least one line.")
+    units: dict[str, int] = {}
     for line in lines:
-        answer = record_movement(engine, person, line["sku"], warehouse, rules.SALE, line["quantity"])
-        sold.append({"sku": line["sku"], "quantity": line["quantity"], "balance": answer["balance"]})
-    return {"warehouse": warehouse, "lines": sold}
+        rules.check_units(line["quantity"])
+        units[line["sku"]] = units.get(line["sku"], 0) + line["quantity"]
+    order = sorted(units.items())
+
+    def work() -> dict:
+        # Always in the order of the codes: two orders with the same products never wait for each other.
+        return {"warehouse": warehouse, "lines": [
+            {"sku": sku, "quantity": quantity, "balance": change_balance(session, person, sku, warehouse, -quantity, rules.SALE)[1]}
+            for sku, quantity in order]}
+
+    with transaction(engine) as session:
+        return once(session, key, {"by": person.id, "order": [warehouse, *map(list, order)]}, work)
 
 
```

`record_movement` abre a própria transação, então um laço sobre ela só consegue dar meios pedidos. As peças a juntar estão um nível abaixo: uma `transaction`, `once` para a chave e `change_balance` para cada produto. A ordem das travas é a parte que nenhum teste simples mostra. Um pedido de lâmpadas e cabos ao lado de um de cabos e lâmpadas segurariam, cada um, uma linha de que o outro precisa, e o PostgreSQL pararia um deles. Ordenar uma vez resolve as travas, a resposta e a comparação da requisição repetida.

Somar primeiro as linhas de um produto dá uma movimentação e uma recusa sobre a quantidade inteira. Isso também esconde uma coisa: 5 e -2 somam 3, então cada linha é conferida antes da soma. O verificador não vê quanto tempo as travas duram. Um pedido com centenas de linhas segura muitos saldos, e todo mundo que vende espera por ele, então a rota deveria ter um limite de linhas.

## 10. Produtos sem nome

[`app/schemas.py`](../../practice/m11/products-without-a-name/answer/app/schemas.py)

```diff
@@ -3,5 +3,5 @@
 from typing import Annotated, Literal
 
-from pydantic import BaseModel, ConfigDict, Field
+from pydantic import BaseModel, ConfigDict, Field, field_validator
 
 from app.rules import LONGEST_NAME, USERNAME
@@ -37,4 +37,11 @@
     sku: Sku
     name: Name
+
+    @field_validator("name")
+    @classmethod
+    def has_text(cls, name: str) -> str:
+        if not name.strip():
+            raise ValueError("The name needs more than spaces.")
+        return name
 
 
```

[`migrations/versions/0005_products_have_a_name.py`](../../practice/m11/products-without-a-name/answer/migrations/versions/0005_products_have_a_name.py)

```diff
@@ -1,3 +1,2 @@
-# This migration has defects on purpose. It belongs to a challenge.
 """every product has a name"""
 from alembic import op
@@ -12,10 +11,10 @@
 
 def upgrade() -> None:
-    op.execute("UPDATE products SET name = btrim(name)")
-    op.execute("DELETE FROM products WHERE name = '' AND id NOT IN (SELECT product_id FROM movements)")
-    op.execute("UPDATE products SET name = 'Unknown' WHERE name = ''")
-    op.create_check_constraint(op.f(NAME), "products", "name <> ''")
+    # The code is the only thing that the shop surely knows about these products.
+    op.execute("UPDATE products SET name = sku WHERE btrim(name) = ''")
+    op.create_check_constraint(op.f(NAME), "products", "btrim(name) <> ''")
 
 
 def downgrade() -> None:
-    pass
+    """The rule goes away. The names stay: a product called by its code is better than one without a name."""
+    op.drop_constraint(op.f(NAME), "products", type_="check")
```

A migração limpava mais do que foi pedido. Ela tirava espaços de nomes que estavam certos, apagava os produtos sem histórico e dava "Unknown" aos outros, então três produtos ficavam com o mesmo nome e ninguém sabia qual era qual. A volta não fazia nada. Um banco vazio não mostra nada disso.

O conserto toca só as linhas que quebram a regra, e usa a única coisa que com certeza é verdade sobre elas, o código. A segunda metade é fácil de esquecer. O esquema da 1.0 aceita um nome de um espaço, então com a restrição nova uma requisição que funcionava viraria um 500. Quando uma regra entra no banco, procure a porta que agora precisa explicá-la. O verificador não vê que nomes mudaram sem deixar rastro. Antes da entrega, liste os produtos que vão mudar e mande a lista para Marina: ela talvez saiba os nomes de verdade.

## 11. Esperar com um limite

[`app/database.py`](../../practice/m11/waiting-with-a-limit/answer/app/database.py)

```diff
@@ -1,8 +1,7 @@
-# This file has defects on purpose. It belongs to a challenge.
 """The only place that knows how to reach PostgreSQL."""
 from collections.abc import Iterator
 from contextlib import contextmanager
 
-from sqlalchemy import Engine, create_engine, event, select
+from sqlalchemy import Engine, create_engine, make_url, select
 from sqlalchemy.exc import InterfaceError, OperationalError, ProgrammingError, SQLAlchemyError
 from sqlalchemy.orm import Session
@@ -17,13 +16,14 @@
 
 
-def build_engine(url: str, lock_seconds: int | None = 5) -> Engine:
+def build_engine(url: str, lock_seconds: int | None = None) -> Engine:
+    """Without lock_seconds nothing limits a wait: a migration may need to wait for the one that came first."""
+    if lock_seconds is not None:
+        # PostgreSQL reads these options when the connection begins, so no transaction can undo them.
+        address = make_url(url)
+        options = f"{address.query.get('options', '')} -c lock_timeout={lock_seconds}s"
+        url = address.update_query_dict({"options": options.strip()})
     # pool_pre_ping replaces a connection that died while the database was away.
     # hide_parameters keeps the values of a failed statement, such as the hash of a password, out of the error.
-    engine = create_engine(url, pool_pre_ping=True, hide_parameters=True, connect_args={"connect_timeout": 3})
-    if lock_seconds is not None:
-        @event.listens_for(engine, "connect")
-        def limit(connection, record) -> None:
-            connection.execute(f"SET lock_timeout = '{lock_seconds}s'")
-    return engine
+    return create_engine(url, pool_pre_ping=True, hide_parameters=True, connect_args={"connect_timeout": 3})
 
 
```

[`app/settings.py`](../../practice/m11/waiting-with-a-limit/answer/app/settings.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """Everything that changes from one machine to another comes from the environment."""
 import os
@@ -35,4 +34,12 @@
 
 
+def read_lock_seconds(environment: Mapping[str, str]) -> int:
+    """From 1 to 60. For PostgreSQL, 0 would mean no limit, so it is refused like any other mistake."""
+    text = environment.get(LOCK_SECONDS, "5")
+    if text not in map(str, range(1, 61)):
+        raise RuntimeError(f"{LOCK_SECONDS} must be a whole number from 1 to 60")
+    return int(text)
+
+
 def load_settings(environment: Mapping[str, str] = os.environ) -> Settings:
     """Fail at startup, with the name of the variable and never its value.
@@ -49,3 +56,3 @@
         raise RuntimeError(f"The password in {DATABASE_URL} is public. Choose another one, "
                            f"or set {ENVIRONMENT}={PRACTICE} on your own machine")
-    return Settings(database_url=url, practice=kind == PRACTICE, lock_seconds=int(environment.get(LOCK_SECONDS, "5")))
+    return Settings(database_url=url, practice=kind == PRACTICE, lock_seconds=read_lock_seconds(environment))
```

Um `SET` dentro de uma transação é desfeito com ela. O código o executava quando a conexão nascia, então ele fazia parte da primeira transação: se ela terminava bem, o limite ficava, e se uma regra recusava a requisição, o limite ia embora em silêncio. A resposta passa `lock_timeout` nas opções da conexão, que existem antes de qualquer transação, e as junta com as que o endereço já tinha. Sem esse cuidado, os testes sairiam do próprio esquema.

Para o PostgreSQL, o número 0 quer dizer "sem limite", o contrário do que espera quem escreve 0. O padrão de `build_engine` era o terceiro buraco: uma migração que espera por outra está fazendo a coisa certa. O verificador não decide o melhor número. Cinco segundos é um palpite até você medir um dia cheio. O limite também não cura a causa: uma transação esquecida precisa que alguém a encontre e a termine.

## 12. Causas no log

[`tools/causes.py`](../../practice/m11/causes-in-the-log/answer/tools/causes.py)

```diff
@@ -1,3 +1,2 @@
-# This file has defects on purpose. It belongs to a challenge.
 """Group the failures of the log by their cause.
 
@@ -11,24 +10,41 @@
 
 
-def cause_of(entry: dict) -> str:
-    return f"{entry['error']} at {entry['where']}" if entry["event"] == "defect" else entry["reason"]
+def entries(lines: Iterable[str]) -> list[dict]:
+    """The lines of the service. The rest of the file, such as a message of the server, is not JSON or has no event."""
+    found = []
+    for line in lines:
+        try:
+            entry = json.loads(line)
+        except ValueError:
+            continue
+        if isinstance(entry, dict) and "event" in entry:
+            found.append(entry)
+    return found
+
+
+def cause_of(entry: dict) -> str | None:
+    if entry["event"] == "defect":
+        return f"{entry['error']} at {entry['where']}"
+    return entry["reason"] if entry["event"] == "database unavailable" else None
 
 
 def causes(lines: Iterable[str]) -> list[dict]:
     """One item for each cause, and the one with more requests first."""
-    groups: dict[str, dict] = {}
-    cause = "unknown"
-    for line in lines:
-        entry = json.loads(line)
-        if entry["event"] in ("defect", "database unavailable"):
-            cause = cause_of(entry)
-        elif entry["event"] == "request" and entry["status"] >= 500:
-            group = groups.setdefault(cause, {
-                "cause": cause, "requests": 0, "people": 0, "routes": [], "first": entry["time"], "last": entry["time"]})
-            group["requests"] += 1
-            group["people"] += "user" in entry
-            group["routes"] = sorted({*group["routes"], entry["route"]})
-            group["last"] = entry["time"]
-    return sorted(groups.values(), key=lambda one: (-one["requests"], one["first"]))
+    known = entries(lines)
+    # First every reason, and then the requests: with several copies, the order of the lines says nothing.
+    reasons = {entry["request"]: cause_of(entry) for entry in known if cause_of(entry)}
+    groups: dict[str, list[dict]] = {}
+    for entry in known:
+        if entry["event"] == "request" and entry["status"] >= 500:
+            groups.setdefault(reasons.get(entry["request"], f"status {entry['status']}"), []).append(entry)
+    result = [{
+        "cause": cause,
+        "requests": len(group),
+        "people": len({entry["user"] for entry in group if "user" in entry}),
+        "routes": sorted({entry["route"] for entry in group if "route" in entry}),
+        "first": min(entry["time"] for entry in group),
+        "last": max(entry["time"] for entry in group),
+    } for cause, group in groups.items()]
+    return sorted(result, key=lambda one: (-one["requests"], one["first"]))
 
 
```

A ferramenta acreditava no vizinho: o último motivo que ela lia era a causa da próxima falha. Isso só é verdade enquanto acontece uma requisição por vez. Com duas juntas, uma recebia o motivo da outra, e uma falha sem motivo herdava um antigo. O número da requisição existe exatamente para juntar linhas que estão longe uma da outra. A resposta lê primeiro todos os motivos e depois as requisições, então a ordem não importa, e usa o menor e o maior horário.

Um arquivo real também tem linhas do servidor e uma linha cortada no meio. Uma delas não pode parar o diagnóstico, e `42` também é JSON válido. O verificador não vê a memória: a resposta guarda todas as linhas, o que serve para uma manhã e não para um ano. Ela também não consegue contar quem desistiu antes de mandar uma requisição.

---

[Guia](../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../challenges/README.pt-BR.md)
