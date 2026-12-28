# Defect from an Issue: solução

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Arquivos

A correção é uma condição. O valor do projeto está no caminho até ela, que a próxima seção mostra. Acrescente este defeito também ao seu `tools/defects.json`.

[`app/catalog.py`](../../../practice/m09/defect-from-an-issue/answer/app/catalog.py)

```diff
@@ -1,3 +1,2 @@
-# This project has one defect on purpose. Several files have this line, so it does not say where the defect is.
 """Products and warehouses: record them, find them and list them."""
 from sqlalchemy import Engine, func, select
@@ -65,5 +64,6 @@
         product = product_id(session, sku)
         reserved = select(func.sum(Reservation.quantity)).where(
-            Reservation.product_id == product, Reservation.state == OPEN).scalar_subquery()
+            Reservation.product_id == product, Reservation.warehouse_id == Warehouse.id,
+            Reservation.state == OPEN).scalar_subquery()
         quantity = func.coalesce(Balance.quantity, 0)
         rows = session.execute(
```

[`tests/test_catalog.py`](../../../practice/m09/defect-from-an-issue/answer/tests/test_catalog.py)

```diff
@@ -27,4 +27,14 @@
     assert [(one["sku"], one["quantity"], one["available"]) for one in items] == [
         ("CABLE-10", 65, 5), ("LAMP-E27", 25, 25), ("SWITCH-1", 0, 0)]
+
+
+def test_units_set_aside_in_one_warehouse_do_not_reduce_the_other(shop):
+    """South showed 3 of its 8 switches, because 5 were set aside in North. Both warehouses need units here."""
+    for warehouse, quantity in (("NORTH", 9), ("SOUTH", 8)):
+        shop.post("/movements", json={"sku": "SWITCH-1", "warehouse": warehouse, "reason": "purchase", "quantity": quantity})
+    for warehouse, quantity in (("NORTH", 5), ("SOUTH", 1)):
+        shop.post("/reservations", json={"sku": "SWITCH-1", "warehouse": warehouse, "quantity": quantity, "reference": "ORDER-7"})
+    assert shop.get("/products/SWITCH-1/balances").json()["balances"] == [
+        {"warehouse": "NORTH", "quantity": 9, "available": 4}, {"warehouse": "SOUTH", "quantity": 8, "available": 7}]
 
 
```

## Verificação

Executado no Linux com PostgreSQL 17 em Docker. O fato que falta está em "Ninguém no Sul separou nada": ele não diz que alguém no **Norte** separou. Com 9 interruptores no Norte, 8 no Sul e 5 separados no Norte, a primeira versão responde como o Bruno viu (encurtado):

```text
python call.py ana GET /products/SWITCH-1/balances
200 ... {"warehouse":"NORTH","quantity":9,"available":4},{"warehouse":"SOUTH","quantity":8,"available":3} ...
python call.py ana POST /movements sku=SWITCH-1 warehouse=SOUTH reason=sale quantity=8
201 {"id":10,"sku":"SWITCH-1","warehouse":"SOUTH","change":-8,"reason":"sale","balance":0}
python call.py ana GET /products/SWITCH-1/balances
200 ... {"warehouse":"NORTH","quantity":9,"available":4},{"warehouse":"SOUTH","quantity":0,"available":-5} ...
```

A venda estava certa: havia 8 unidades livres no Sul. A tela estava errada. O teste de regressão falha antes da correção, enquanto os outros 204 passam:

```text
FAILED tests/test_catalog.py::test_units_set_aside_in_one_warehouse_do_not_reduce_the_other
1 failed, 19 passed in 1.93s
```

Depois dela, o verificador diz `m09/defect-from-an-issue: 0 problem(s).` e a suíte termina com `205 passed`.

## Decisões

- **O palpite foi verificado e recusado, e não ignorado.** Se a venda esquecesse mesmo as reservas, vender 5 quando só 4 estão livres no Norte funcionaria. Ela responde 409, então a venda olha para as reservas. Uma requisição evitou uma mudança na função mais delicada do serviço.
- **O número negativo foi a melhor pista.** Nenhuma regra do estoque consegue produzir -5, então o número vem de uma consulta que só lê. Isso aponta para `list_balances`, onde as reservas eram somadas para o produto inteiro e descontadas de cada depósito.
- **`greatest(..., 0)` foi recusado.** Ele remove o "menos cinco" de que o Bruno reclamou e mantém o 3 que o fez perder um cliente.
- **Não há linhas para corrigir.** O defeito estava em uma leitura. `python tools/sql.py queries/disagreements.sql` devolve 0 linhas, porque cada saldo continua de acordo com o histórico.

Um bom par de respostas. Ao Bruno: "Você tinha razão sobre os 8 interruptores. A tela descontava os 5 que o Norte tinha separado, e agora só conta os do Sul. A venda estava certa, e ninguém consegue vender unidades prometidas. Obrigado por escrever o menos cinco: ele mostrou onde procurar." À Marina: "As vendas podem continuar, e nunca deixaram de estar certas. A tela mostrava menos unidades livres do que havia, em um depósito quando o outro tinha separado algumas, então alguns clientes ouviram um não errado. Vale a pena ligar para quem queria os 6 interruptores."

## O que ficou de fora

Juntar os dois cálculos em um só e mostrar na tela quem separou as unidades. As duas ideias são boas, e nenhuma é este defeito. Uma correção misturada com uma melhoria é mais difícil de revisar e de desfazer. Elas viram duas issues novas.

## Extensões

1. `test_units_set_aside_stay_in_the_balance_and_are_not_available` chegou mais perto: ele separa 20 lâmpadas no Norte e chama `units`, que devolve os dois depósitos. Depois olha só para `[0]`, que é o Norte. O número errado estava na resposta, e ninguém o comparou. Compare a resposta inteira quando ela é pequena.
2. A proteção mais barata é um teste que vende exatamente o que a tela mostra, em cada depósito, e é recusado com uma unidade a mais. Ele não se importa com a forma de cada cálculo. Uma expressão compartilhada também é boa, e tem um preço: a venda soma um lugar só, com um bloqueio, e a tela soma todos os lugares de uma vez.

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para o projeto](../README.pt-BR.md)
