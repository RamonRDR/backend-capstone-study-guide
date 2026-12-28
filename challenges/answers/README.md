# Challenges: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## 1. The same code twice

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

The function asked about the name, and the table protects the code. So a repeated code passed the question, met the unique constraint and became a 500, and a repeated name was refused without a reason. You notice it when you compare what the function asks with what the table promises. The repair lets the database decide: `ON CONFLICT DO NOTHING` inserts or returns no row, and no row means that the code was taken.

Asking about the code first and inserting later also passes the checker, because its tests send one request at a time. With two equal requests together, both would find nothing, and the second would fail with 500 again. The checker does not see that difference, and a reviewer should. An update in place of the refusal is worse: the second person would rename the warehouse of the first one without knowing it.

## 2. What stopped selling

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

There were three mistakes. The query joined the balances and the sales of a product directly, so each balance was counted once for each sale: 25 lamps and two sales gave 50. The date in the `WHERE` removed the recent sales before the question "which was the last one?", so a product sold yesterday looked forgotten because of an old sale. And a common `JOIN` lost the products without any sale, which are the best candidates for the promotion.

The repair sums each side alone, in its own subquery, and only then joins them, with a `LEFT JOIN` for the sales. You notice all three when you count by hand a product with two sales, one with an old and a recent sale, and one that was never sold. The checker does not see that the date is fixed inside the query. For a report of every month, it should become a parameter.

## 3. The shelf with a limit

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

The rule compared the wrong number. It looked at the units that enter, and one request never brings more than a million, so the condition was never true. What must fit is the balance after the change. A test that tries the edge shows it: 10 places free, buy 11. The second hole was silent: the new refusal had no line in the table of problems, so the first refused purchase would become a 500, exactly what the work wanted to remove.

The rule lives in `balance_after`, so purchases, corrections and transfers receive it together, and the transaction undoes the origin of a refused transfer. The status is 409 because the request is well written and does not fit the stock of now. The checker does not see whether `docs/api.md` names the new type, or whether the database refuses the number by itself. A client needs the first one before the delivery.

## 4. Tests that notice nothing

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

Each test had a different way of seeing nothing. "Something changed" is true for the right result and also for most wrong ones. Asking whether a field exists says nothing about its value. A loop with a condition inside passes when no line fits the condition, so a history without any transfer was green. And the last test caught its own failure and only printed a message.

The repair compares with numbers counted by hand: 25 and 0 become 15 and 10. The quantity 10 is a good choice, because the two balances are then different, and an exchange can be seen. You notice such tests by breaking the service on purpose and running them, and not by reading that they passed. The checker knows only four defects. It does not say that the suite is complete: nothing here tries a refused transfer that already changed one side.

## 5. The history of one warehouse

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

The filter ran in Python, after the database had already cut the page. The two newest movements of the lamp are from South, so the first page of North with a limit of 2 had nothing, and `next` still pointed to more. No line was lost for a client that follows every page, and this is why it looked right on a machine with few rows. The condition belongs to the query, before the `LIMIT`, so that the page and the extra row are counted among the right lines.

The function `warehouse_id` also gives the 404 for free, while a comparison with the text of the code would turn a typing mistake into an empty list. The type `schemas.Code` gives the 422. The checker does not measure anything: in a large table, a warehouse with few movements makes PostgreSQL read many lines of the others. Measure before you add an index with `warehouse_id`.

## 6. The forgotten password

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

The happy path worked, and the four holes were around it. The tokens stayed open, so whoever had entered with the stolen password continued inside for up to one hour, which is the case where the change matters most. `active=True` brought back someone who had left the shop. An unknown name changed no row, and the command still answered "Done.". And the minimum of 12 characters existed only in `add`, so a second door had a weaker lock.

You notice them by asking what else is true about a person besides the password. The new hash and the end of the tokens are in one transaction, so there is no moment with only half of it. The checker does not see who runs the command or how the new password reaches Ana: today one person knows the password of another. It also leaves no record of the change, and a real shop would ask for one.

## 7. The second delivery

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

The change skipped the check of the state and then did the whole work again: another sale, and the last person signed as the one who closed. It also read the reservation without the lock, so two requests could see it open. The state is what makes this operation repeatable. When it already says what the client asked for, there is nothing left to do except to answer, before any write. The lock comes first, because the answer of a request that waited must use the new state.

No idempotency key is needed: the reservation has a number, and it can end only once. A sale is different, because two equal sales may both be real. The checker does not read `docs/api.md`, which still promises a 409 for the second time. It also does not decide the hard question: a second person who presses "deliver" by mistake now sees a success, and only `state` and the history tell the truth.

## 8. Counting the shelf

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

The old function wrote the counted number over whatever was there. If 5 lamps were sold during the count, the balance returned to a number from before the sale. The number `seen` is an optimistic check: nobody holds a lock while Marina walks, and the service only asks at the end whether the world is still the same. That comparison needs a lock of its own, a short one. Without it, the sale can end between the comparison and the write, and the test with a sale in the middle finds exactly this.

Applying the difference to the new balance looks kinder, and it is a guess: the service cannot know whether the 5 lamps left the shelf before or after they were counted. The checker does not see a sale and a purchase that bring the balance back to the same number. A version number for each balance would notice them, at the cost of a new column.

## 9. An order with many lines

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

`record_movement` opens its own transaction, so a loop over it can only give half orders. The pieces to join are one level below: one `transaction`, `once` for the key, and `change_balance` for each product. The order of the locks is the part that no simple test shows. An order of lamps and cables beside one of cables and lamps would each hold a row that the other one needs, and PostgreSQL would stop one of them. Sorting once solves the locks, the answer and the comparison of the repeated request.

Adding the lines of one product first gives one movement and a refusal about the whole quantity. It also hides something: 5 and -2 add up to 3, so each line is checked before the sum. The checker does not see how long the locks last. An order with hundreds of lines keeps many rows, and every seller waits for it, so the route should have a limit of lines.

## 10. Products without a name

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

The migration cleaned more than it was asked. It removed spaces from names that were right, deleted the products without a history, and gave "Unknown" to the others, so three products had the same name and nobody could tell them apart. The way back did nothing. An empty database shows none of this.

The repair touches only the rows that break the rule, and uses the one thing that is surely true about them, the code. The second half is easy to forget. The schema of 1.0 accepts a name of one space, so with the new constraint a request that used to work would become a 500. When a rule enters the database, look for the door that must now explain it. The checker does not see that names changed without a trace. Before the delivery, list the products that will change and send the list to Marina: she may know the real names.

## 11. Waiting with a limit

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

A `SET` inside a transaction is undone with it. The code ran it when the connection was born, so it was part of the first transaction: if that one ended well, the limit stayed, and if a rule refused the request, the limit went away in silence. The answer gives `lock_timeout` in the options of the connection, which exist before any transaction, and joins them with the ones that the address already had. Without that care, the tests would leave their own schema.

For PostgreSQL, the number 0 means "no limit", the opposite of what someone who writes 0 expects. The default of `build_engine` was the third hole: a migration that waits for another one is doing the right thing. The checker does not decide the best number. Five seconds is a guess until you measure a busy day. The limit also does not cure the cause: a forgotten transaction needs someone to find it and end it.

## 12. Causes in the log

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

The tool believed in the neighbor: the last reason that it read was the cause of the next failure. That is true only while one request happens at a time. With two together, one received the reason of the other, and a failure without a reason inherited an old one. The number of the request exists exactly to join lines that are far from each other. The answer reads every reason first and the requests after it, so the order does not matter, and it takes the smallest and the largest time.

A real file also has lines of the server and a line cut in the middle. One of them must not stop the diagnosis, and `42` is valid JSON too. The checker does not see the memory: the answer keeps every line, which is fine for one morning and not for a year. It also cannot count who gave up before sending a request.

---

[Guide](../../README.md) · [Back to the statements](../../challenges/README.md)
