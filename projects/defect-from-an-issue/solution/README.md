# Defect from an Issue: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

The repair is one condition. The value of the project is in the way to it, which the next section shows. Add this defect to your `tools/defects.json` too.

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

## Verification

Run on Linux with PostgreSQL 17 in Docker. The missing fact is in "Nobody in South set anything aside": he does not say that someone in **North** did. With 9 switches in North, 8 in South and 5 set aside in North, the first version answers as Bruno saw it (shortened):

```text
python call.py ana GET /products/SWITCH-1/balances
200 ... {"warehouse":"NORTH","quantity":9,"available":4},{"warehouse":"SOUTH","quantity":8,"available":3} ...
python call.py ana POST /movements sku=SWITCH-1 warehouse=SOUTH reason=sale quantity=8
201 {"id":10,"sku":"SWITCH-1","warehouse":"SOUTH","change":-8,"reason":"sale","balance":0}
python call.py ana GET /products/SWITCH-1/balances
200 ... {"warehouse":"NORTH","quantity":9,"available":4},{"warehouse":"SOUTH","quantity":0,"available":-5} ...
```

The sale was right: there were 8 units free in South. The screen was wrong. The regression test fails before the repair, while the other 204 tests pass:

```text
FAILED tests/test_catalog.py::test_units_set_aside_in_one_warehouse_do_not_reduce_the_other
1 failed, 19 passed in 1.93s
```

After it, the checker says `m09/defect-from-an-issue: 0 problem(s).` and the suite ends with `205 passed`.

## Decisions

- **The guess was checked and refused, not ignored.** If the sale really forgot the reservations, selling 5 of the 4 free ones in North would work. It answers 409, so the sale looks at them. One request saved a change in the most delicate function of the service.
- **The negative number was the best clue.** No rule of the stock can produce -5, so the number comes from a query that only reads. That points to `list_balances`, where the reservations were added up for the whole product and taken away from every warehouse.
- **`greatest(..., 0)` was refused.** It removes the "minus five" that Bruno complained about, and leaves the 3 that made him lose a customer.
- **There are no rows to repair.** The defect was in a reading. `python tools/sql.py queries/disagreements.sql` returns 0 rows, because each balance still agrees with its history.

One good pair of answers. To Bruno: "You were right about the 8 switches. The screen was taking away the 5 that North had set aside, and now it only counts the ones of South. The sale was correct, and nobody can sell promised units. Thank you for writing the minus five: it showed us where to look." To Marina: "The sales can continue, and they never stopped being right. The screen showed fewer free units than there were, in one warehouse when the other had set some aside, so some customers heard a wrong no. It is worth calling the one of the 6 switches."

## What was left out

Joining the two calculations in one, and showing on the screen who set the units aside. Both are good, and neither is this defect. A repair that is mixed with an improvement is harder to review and harder to undo. They become two new issues.

## Extensions

1. `test_units_set_aside_stay_in_the_balance_and_are_not_available` came closest: it sets 20 lamps aside in North and calls `units`, which returns both warehouses. Then it looks only at `[0]`, which is North. The wrong number was in the answer, and nobody compared it. Compare the whole answer when it is small.
2. The cheapest protection is a test that sells exactly what the screen shows, in each warehouse, and is refused with one more. It does not care how each side calculates. A shared expression is also good, and has a price: the sale adds up one place under a lock, and the screen adds up every place at once.

---

[Guide](../../../README.md) · [Back to the project](../README.md)
