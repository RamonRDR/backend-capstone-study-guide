# Mid-level Mock Interview: answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Stage 1: A decision and its price

"I keep each balance in a table, beside the history that explains it. It is the same fact in two places, so many people would disagree.

The options were only the number, only the history, or both. Only the number is simple, but the manager wanted to know why a number is what it is. Only the history cannot contradict itself, but each sale would add up a list that always grows, and there would be no single row to lock when two people sell at once.

I chose both, changed in one transaction and by one function. The price is that they can disagree if someone writes in the tables by hand, so there is a query that looks for disagreements, and it runs after the tests.

I would change it if the lock on the balance became a queue that people notice, for example with one very popular product. Then I would measure first, and look at a shorter update or at splitting the balance. I wrote this in a decision record, so whoever comes later can disagree with the reasons and not only with the code."

**Rubric**

- Chooses a decision that has a real alternative
- Gives the refused options their real advantages
- Connects the reason to a need of the client, not to a taste
- Names the price that is paid today
- Says which evidence would reopen the decision

## Stage 2: A feature in the middle of the delivery

"I would not answer 'yes, it is small' or 'no, it is late'. I would ask: 'what will you do with this number on that day?' If they pay a commission, a wrong number is serious. If they are curious, it can wait. Then: 'who may see it?', because a seller may not like that the others see their number.

Suppose that it is for the commission, once a month. I would say: 'I understand why you need it. For this first month, I can send you the numbers from the database on the day, checked by hand. The page in the system would come two weeks after the transfers. If you prefer the page on the same day, the transfers go out, and the shops continue to call each other. Which one hurts more?'

After the call, I would write the answer and send it, because a decision by telephone changes in the memory of both sides. I would open an issue with an example, put it in the plan and keep the old plan readable. The team must know the same day too.

I would not promise to work at night in silence. If the estimate of the transfers was already at risk, this is the moment to say it, and not two days before the date."

**Rubric**

- Asks what the number is for before talking about size
- Offers a small way to serve the date without the whole feature
- Shows what leaves if this enters, and lets the client choose
- Keeps the tests and the quality out of the negotiation
- Writes the decision down and tells the team

## Stage 3: Review a change

"The most serious point is the `delete`. The history is how this service explains a number, and the sale really was recorded. After the undo, nobody knows that it existed or who removed it. I would add a movement with the opposite change, the person who did it and the number of the movement that it undoes.

Second, two clicks. Both requests read the movement, both change the balance, and the second `delete` finds nothing and does not complain. Ten lamps come back twice, and 35 appear where there were 25. A unique constraint on the column that says what was undone would let only one pass.

Third, who may do it, and what. Any seller can undo a correction of a manager, so the rule about corrections has a back door. Undoing one side of a transfer breaks the other side. And undoing a purchase takes units away without asking whether they were sold or set aside. If they were sold, the `CHECK` refuses and the client sees 500. If they were set aside, it passes in silence.

Smaller things: a number that does not exist gives 500 and not 404, and the logic is in the route, while `change_balance` already has the lock and the rule.

I would begin the review by saying that the need is right and that the balance is changed in one statement, which is good. And I would ask Marina one question: until when may someone undo?"

**Rubric**

- Puts the lost history first, or gives a good reason for another order
- Finds that two requests give the units back twice
- Finds the open door: corrections, transfers or purchases that cannot be undone like a sale
- Proposes a design that uses what the project already has
- Separates what blocks the change from what is a detail, with respect for the author

## Stage 4: Prove it with a test

"Starting two threads and hoping is not enough, because one may finish before the other begins, and the test would pass without the constraint. So the test plays the first request itself.

I record a sale of 10. Then the test opens its own connection to PostgreSQL, begins a transaction, locks the balance and inserts the opposite movement, without a commit. Now I send the undo through the API in another thread. It must stop, because the first one holds what it needs. I ask PostgreSQL, with `pg_blocking_pids`, until it says that someone waits for my connection, with a limit of some seconds so that the test fails and does not hang. Then I update the balance and commit.

The API continues, finds that the sale was already undone and answers 409. I check the state, not only the status: the balance is back to 25, there is exactly one opposite movement, and the history still explains the balance.

At last, I remove the constraint for a moment and run the test. If it still passes, it proves nothing. I would not mock the database, because the lock and the constraint are exactly what I want to see."

**Rubric**

- Explains why two threads alone depend on luck
- Makes the test hold something and waits for a fact, not for a time
- Checks the balance and the history, not only the status
- Sees the test fail without the protection

## Stage 5: A complaint with a number

"The log says what and where, and not why. A reservation was sent by the user 2, and the database refused a write with an `IntegrityError`: some constraint said no, and the code did not expect it. Line 94 of `stock.py` tells me which `INSERT` it was. The service and the database work, because other reservations pass, so I do not restart anything.

The log does not have the values, on purpose. So I ask the seller for the product, the warehouse, the quantity and the reference. Then I list the constraints of the table `reservations` in the real database and compare them with the migrations. If there is one that the code does not know, someone created it by hand or a newer migration did.

With the values, I repeat the request in my environment, with the same constraints, until I see the same error. Then comes a test that fails, and the decision: either the rule is right and the service must answer 409 with a reason, or the rule is wrong and it leaves the database in a migration. That is a question for the client, not for me.

To the seller I say today: 'nothing was reserved, and nothing was lost. Please write this one on paper, and send me the product and the number of the order. I will tell you by four o'clock what I found.' And I do that at four, even without the answer."

**Rubric**

- Reads from the lines what is known: person, route, kind of error, place
- Says what is missing in the log and asks the person for it
- Compares the constraints of the real database with those of the code
- Repeats the failure and writes a test before the repair
- Gives the seller a way to work today and a moment for the next news

**Lessons:** [Decision Records](../../../../modules/m02/decision-records/README.md), [Estimating and Replanning](../../../../modules/m01/estimating-and-replanning/README.md), [Scope and Non-goals](../../../../modules/m01/scope-and-non-goals/README.md), [Balance and History](../../../../modules/m03/balance-and-history/README.md), [Permission on Each Operation](../../../../modules/m05/permission-on-each-operation/README.md), [Testing Simultaneous Requests](../../../../modules/m06/testing-simultaneous-requests/README.md), [Diagnosing a Failure](../../../../modules/m08/diagnosing-a-failure/README.md)

---

[Guide](../../../../README.md) · [Back to the statements](../../../../interviews/mocks/mid/README.md)
