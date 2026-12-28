# Junior Mock Interview

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Difficulty:** foundational · 30 minutes

Use a clock and answer aloud. Do not open the answers before the end. Give one point for each line of the rubric that you covered.

## Context

You apply for a first job as a backend developer, in a small team that maintains the internal systems of shops. The person who interviews you read your resume, saw Stockhouse in it and did not open the code. They want to hear how you think, so say aloud what you are looking at and what you do not know.

## Stage 1: Present a service that you built

**6 minutes**

"Tell me about this Stockhouse, in about three minutes. Then I will ask you two questions: which part was the hardest, and what does the project not prove?"

## Stage 2: Read a function

**8 minutes**

"This function should say how many units, of all the products, are in one warehouse. North has 25 lamps and 65 cables. East was recorded yesterday and has never received anything. There is no warehouse with the code WEST. What does the function answer for `NORTH`, for `EAST` and for `WEST`? What would you change, and which tests would you write?"

```python
def warehouse_total(engine: Engine, code: str) -> dict:
    with transaction(engine) as session:
        units = session.scalar(
            select(func.sum(Balance.quantity))
            .join(Warehouse, Warehouse.id == Balance.warehouse_id)
            .where(Warehouse.code == code))
    return {"warehouse": code, "units": units}
```

## Stage 3: Two people sold the last unit

**7 minutes**

"One lamp is left. Two sellers press the button in the same second, and both read 'sold'. The code reads the balance, checks that it is at least 1 and writes the new number, all in one transaction. How did this happen? How would you stop it, and what does the second seller see then?"

## Stage 4: A sentence that is not clear

**5 minutes**

"A client writes: 'I want the system to warn us about old products.' You have five minutes with them. What do you ask, and what do you do after the call?"

## Stage 5: Friday, five in the afternoon

**4 minutes**

"You have a small change ready to deliver. One test fails, and it seems to have nothing to do with your change. You run it again, and it passes. A colleague says 'send it'. What do you do?"

---

[Guide](../../../README.md) · [Answers](../../../interviews/mocks/junior/answers/README.md)
