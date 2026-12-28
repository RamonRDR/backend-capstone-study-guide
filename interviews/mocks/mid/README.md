# Mid-level Mock Interview

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Difficulty:** intermediate · 45 minutes

Use a clock and answer aloud. Do not open the answers before the end. Give one point for each line of the rubric that you covered.

## Context

The team of four people keeps a stock service like Stockhouse in use by several shops. They look for someone who can take a feature from the conversation with the client to the delivery, almost alone. You may assume that you know the code of Stockhouse 1.0. The interviewer interrupts and asks "why?" often.

## Stage 1: A decision and its price

**6 minutes**

"Choose one technical decision of your project that someone could disagree with. Which options did you have, why did you choose this one, and what would make you change it?"

## Stage 2: A feature in the middle of the delivery

**9 minutes**

"Two weeks are left before a date that was promised. You are in the middle of the transfers between shops. The client calls: 'I also need to see how much each seller sold this month. It is small, right? I need it on the same day.' Play this conversation, and then tell me what you do."

## Stage 3: Review a change

**12 minutes**

"Marina said: 'Ana typed a sale of 10 in place of 1, and we had to call you. Let the person undo it.' A colleague sends this route for Stockhouse 1.0, with one test that sells 10 lamps, undoes the sale and finds 25 again. Take three minutes to read it. Then give me your review, the most serious point first."

```diff
+@private.post("/movements/{id}/undo")
+def undo(number: Number, database: Database) -> dict:
+    with transaction(database) as session:
+        found = session.get(Movement, number)
+        session.execute(update(Balance)
+                        .filter_by(product_id=found.product_id, warehouse_id=found.warehouse_id)
+                        .values(quantity=Balance.quantity - found.change))
+        session.execute(delete(Movement).where(Movement.id == number))
+    return {"undone": number}
```

## Stage 4: Prove it with a test

**8 minutes**

"The colleague corrected everything. Now an undo adds an opposite movement, with a unique column `undoes`. How do you prove that two requests to undo the same sale, arriving together, give the units back once? The test must give the same result a thousand times."

## Stage 5: A complaint with a number

**10 minutes**

"A seller sends a photo of the screen: 'The service failed', request `116fbee15c12c906`. These are the lines of the log with this number. The same person reserves other products without a problem. How do you go from here to a repair? Tell me the steps in order, and what you tell the seller today."

```json
{"level": "error", "event": "defect", "request": "116fbee15c12c906", "error": "IntegrityError", "where": "routes.py:114 > stock.py:100 > stock.py:22 > stock.py:94"}
{"level": "error", "event": "request", "request": "116fbee15c12c906", "method": "POST", "route": "/reservations", "status": 500, "ms": 16, "user": 2}
```

---

[Guide](../../../README.md) · [Answers](../../../interviews/mocks/mid/answers/README.md)
