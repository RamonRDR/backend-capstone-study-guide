# Senior Mock Interview

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Difficulty:** advanced · 60 minutes

Use a clock and answer aloud. Do not open the answers before the end. Give one point for each line of the rubric that you covered.

## Context

The company builds small services for clients that have no technical team. You would lead the backend of two of them, with one junior and one mid-level developer. The interviewer cares about your order: what you look at first, what you leave out, and how you explain it to someone who does not program. Say your assumptions aloud.

## Stage 1: Design a small service from a request

**18 minutes**

"Clave Norte is a fictional music school. Its director writes: 'We have eight rooms and thirty teachers. They book rooms in a shared calendar, and twice this month two teachers arrived at the same room at the same time. Sometimes a teacher does not come and the room stays empty. We want something simple, and perhaps the students could see it one day.' Take me from this message to a design that a team can start. Ask me what you need, and I will answer."

## Stage 2: A deployment that went wrong after a migration

**15 minutes**

"Version 1.1 brings a new rule: an order may have only one open reservation. The migration ran first and worked, and then the copies of the service were replaced one at a time. At 10:05, with one copy of 1.1 and two of 1.0 in use, sellers begin to complain. `GET /ready` answers `ready` in all of them. You have the migration and one failure from a copy of 1.0. A seller tells you: 'the customer wants lamps and cables, and only the lamps enter.' What happened, what do you do in the next ten minutes, and what do you do tomorrow? In version 1.1, the `INSERT` names this index in its `ON CONFLICT`."

```text
# migrations/versions/0005_one_reservation_for_each_order.py
op.create_index("reservations_one_open_by_order", "reservations", ["reference"],
                unique=True, postgresql_where=sa.text("state = 'open'"))

# the log of a copy of 1.0
{"level": "error", "event": "defect", "error": "IntegrityError", "where": "routes.py:114 > stock.py:100 > stock.py:22 > stock.py:94"}
{"level": "error", "event": "request", "method": "POST", "route": "/reservations", "status": 500, "ms": 16, "user": 2}
```

## Stage 3: The slow list

**9 minutes**

"A client says that the list of products takes four seconds on Saturdays. On other days it is fast. A developer of the team proposes a cache, and another one proposes a larger server. You have one afternoon. What do you do?"

## Stage 4: A large change and a near date

**8 minutes**

"The junior developer of your team opens a change with 1,400 lines, on Wednesday. It must be delivered on Friday. In ten minutes you find two things: the main rule has no test of two requests together, and half of the lines rename files. The person worked hard on it and is nervous. What do you do and say?"

## Stage 5: Open the service to the outside

**10 minutes**

"Marina calls: 'From Monday, the sellers will use Stockhouse at home, on their own phones.' Today is Thursday, and the service answers only inside the shop, by HTTP. What must be true before Monday, what can wait, and what do you tell her if not everything fits?"

---

[Guide](../../../README.md) · [Answers](../../../interviews/mocks/senior/answers/README.md)
