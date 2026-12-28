# M01: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Asking the Right Questions

1. If you wrote the same doubts as the answer of M00, all of them pass the test, some only just. "Can a third warehouse open?" seems small, but it decides whether the warehouses are data that someone adds or two names fixed in the code.

2. One way to rewrite them:

- "What happens in the shop if the system stops for one hour?" The answer about a whole day will probably come by itself.
- "How long do products usually stay aside?"
- "What do you want to decide when you look at the charts?"
- "Who may correct a wrong number?"

3. Marina's answers. The rest of the guide uses them, so copy also the ones that you did not ask:

| Question | Answer |
|---|---|
| Can a third warehouse open? | Yes, perhaps next year. |
| Do the spreadsheets stop? | Yes. On the first day we count everything and type the result. |
| What should the second seller see? | That there is not enough, and how many are left. |
| Do you need to see boxes "on the way"? | No. It is enough that they leave one side and enter the other. |
| How long do products stay aside? | Usually two days. A seller releases them by hand. |
| Who may correct the numbers? | Only managers. A seller does not need to see who corrected. |
| What do you want to decide with the charts? | What to buy. A list would do. |
| What happens if the system stops for one hour? | We write on paper and type it later. A whole day would be a problem. |
| Which date matters? | The first of March, before the busy season. |

A good list of questions has few items, no technical word, one subject in each and at least one that could cancel a part of the work. Here, the question about the charts did that.

[Back to the lesson](../asking-the-right-questions/README.md)

## Writing Requirements

1. (a) No service can promise it, and Marina does not need it: one hour on paper is acceptable. What remains of the worry becomes Q4, below. (b) Fast for whom? Nobody complained, so remove it until someone waits. (c) It is a solution. Remove it from here. (d) "Easy" cannot be checked. It becomes Q3, below.

2. What the service does:

| ID | Requirement | From sentence |
|---|---|---|
| R1 | Record products and warehouses, with a code that never repeats | 1 |
| R2 | Say how many units of each product are in each warehouse | 2 |
| R3 | Record entries and withdrawals, and never let a balance go below zero | 3 |
| R4 | Move units between warehouses: both sides change, or neither does | 4 |
| R5 | Set units aside for a customer, and release or deliver them later | 5 |
| R6 | Let only a manager correct a balance, and record who did it | 6 |
| R7 | Explain every balance with its history | 3 and 6 |

R7 is easy to miss. Marina did not ask for a history. She asked who corrected a number and told a story about a number that was wrong, and neither can be explained later if the service keeps only the current number.

3. How well it does it. The two situations are Q2 and Q4. Q2 and Q3 came from the team, not from a sentence, so tell Marina about them:

| ID | Requirement | How it is checked |
|---|---|---|
| Q1 | With 20 simultaneous withdrawals of 1 unit and 5 units in stock, exactly 5 succeed | An automated test |
| Q2 | A repeated request changes the stock once | An automated test |
| Q3 | Someone new starts the service in 15 minutes with the README | A person who never saw the project tries it |
| Q4 | After a stop of the database, the service works again without a restart | An automated test |

Your words may be different. A good list has an ID and an origin on each line, one idea per line, a check for each quality, no technology and nothing that Marina's answers contradict.

[Back to the lesson](../requirements/README.md)

## Acceptance Criteria

1. The three missing lines:

| Before | Action | Expected |
|---|---|---|
| North has 25 lamps, 20 of them set aside | Withdraw 10 | Refused, and the answer says that 5 are available |
| Any number | Withdraw 0 or -5 | Refused, because the quantity must be at least 1 |
| North has 5 lamps | 20 sellers withdraw 1 at the same time | 5 accepted and 15 refused. North has 0 |

The first line shows that the number on the shelf and the number that can be sold are two different things. A withdrawal of -5 would be an entry in disguise, so it is refused instead of corrected in silence.

2. One possible answer. "As a seller, I want to move boxes between warehouses, so that both numbers are right when the truck leaves."

| Before | Action | Expected |
|---|---|---|
| North has 25 lamps and South has 0 | Move 10 to South | Accepted. North has 15 and South has 10, and each one has a new line in its history |
| The same | Move 25 to South | Accepted. North has 0 and South has 25 |
| The same | Move 26 to South | Refused, and the answer says that 25 are available. Neither side changes |
| The same | Move 10 to a warehouse that does not exist | Refused, and the answer says that the warehouse was not found. North still has 25 |

A good answer has both warehouses in each result, at least one exact limit, two refusals that say what the person reads and what stays the same, and no word about tables or addresses.

3. The line of 26. If it ended at "Refused", a service that answers "no" and still changes the balance or writes a line in the history would pass.

[Back to the lesson](../acceptance-criteria/README.md)

## Scope and Non-goals

1. One possible table:

| What | Why | When to look at it again |
|---|---|---|
| App and charts | The decision behind them is what to buy, and a list answers it | After the first month of use |
| Boxes "on the way" | Marina does not need it, and it would make a transfer two steps | If a transfer starts to take days |
| Automatic release of products set aside | A seller does it by hand today | If forgotten reservations block sales |
| Prices, customers and invoices | Nobody asked for them | With a new request |
| "Never fails" | One hour on paper is acceptable, so one server is enough | If the cost of one hour changes |

2. The third warehouse already fits: R1 treats warehouses as records with a code, so a new one is a new record. The email stays out of 1.0: Marina said that a list is enough to decide what to buy, so look at it again with the charts, after the first month. The photo stays out too: no sentence asks for it and no requirement fails. None of them needs a question now, because no answer would change version 1.0.

3. An example: "In version 1.0, products set aside stay aside until a seller releases them, as you do today. The service will show how many are aside. If forgotten ones start to block sales, tell us, and we will study an automatic release. Does this work for the busy season?"

A good message says first what is out, uses the client's words, says what the shop does in the meantime, gives a sign to look at it again and leaves room for a "no".

[Back to the lesson](../scope-and-non-goals/README.md)

## Risks and Unknowns

1. The results on Linux, with PostgreSQL 17 in Docker. First, `--sellers 1`:

```text
sales accepted:        1
sold without stock:    0
balance in the table:  4
```

One seller alone is right, and this is what you see when you test by hand. Then `--sellers 5`:

```text
sales accepted:        5
sold without stock:    0
balance in the table:  4
```

This is the most dangerous one. Nothing was sold without stock, so nobody complains, but the shelf is empty and the table says 4. The next customers will buy units that do not exist. Finally, `--pause 0`:

```text
sales accepted:        20
sold without stock:    15
balance in the table:  4
```

A faster seller does not close the gap. In eight runs here, all 20 sales passed every time, and the final balance was 3 once. Your numbers may be different, because each run has its own timing. Even a run with only 5 sales would not prove that the code is safe.

2. One possible table. The words for chance and loss are a judgment, and yours may differ:

| Risk | Chance | Loss | Answer |
|---|---|---|---|
| Two simultaneous sales pass through the same units | High: it already happened | High | An experiment in the first week, and the test of Q1 before anything depends on it |
| The balance and its history disagree | Medium | High | Both change in one transaction, and a query looks for disagreements |
| The first count is typed wrong | High | Medium | Corrections by a manager, with a record of who did it |
| Marina sees the service only at the end | Medium | High | A demonstration at the end of each milestone |

Below the table, one line keeps the result of the experiment: "Reading and then writing sold 20 units when there were 5, in PostgreSQL 17. R3 needs the test of Q1 and a decision, before the first withdrawal is delivered."

3. An example: "I can only work on weekends, and two of them are taken. Chance high, loss medium. Answer: count only the free ones in the estimate." A good risk says what would happen, what it would cost and an action with a moment. If the action is "try harder", write another one.

[Back to the lesson](../risks-and-unknowns/README.md)

## Vertical Slices

1. Only the third one is a slice. "Create all the tables" becomes "see how many units of each product are in each warehouse", with the tables that this needs. "Write the code of reservations" becomes "set units aside, and see the available quantity go down". "Write the tests" disappears, because each slice brings its own.

2. One possible plan. It is the one that this guide follows:

| Order | Slice | Requirements | Milestone |
|---:|---|---|---|
| 1 | The service starts, reaches the database and says so | Q4 | 0.1 |
| 2 | The tables exist, with sample data and the questions of the client answered | R1, R2, R7 | 0.2 |
| 3 | Record an entry and a withdrawal | R3, Q1 | 0.3 |
| 4 | Transfer between warehouses | R4 | 0.3 |
| 5 | Set aside, release and deliver | R5, Q2 | 0.3 |
| 6 | Log in, limit corrections and record who did it | R6 | 0.4 |
| 7 | Prove the rules, package and deliver | Q3 | 0.5 to 1.0 |

Two lines are not perfect slices, and it is better to say so. Slice 2 has no route yet: Marina sees the answers of queries over sample data. It is still more than "all the tables", because it answers her questions. Slice 7 is about the delivery, so its audience is the person who will run the service.

3. Two examples. Slices 2 and 3 cannot change places, because a withdrawal needs a balance. Slices 4 and 5 can: neither uses the other, so ask Marina which one the shop misses more.

A good plan has something to show on each line, covers every requirement, does the largest risk as soon as possible and still leaves something useful if you stop at any line from 3 on.

[Back to the lesson](../vertical-slices/README.md)

## Issues and Milestones

1. At least these: which products, and what are they for? What happens today when it runs a second time? What should happen: nothing, an error or everything from the start? Is the data that someone changed kept? It also joins two results with "and", so it may be two issues.

2. A commented example, for the sample data:

```markdown
# Load sample data that explains every balance

Milestone: 0.2. Requirements: R1, R2, R7.

## Why
Marina needs numbers that look like her shop to judge the answers of the service.

## Ready when
- [ ] One command loads lamps, cables and switches, and the warehouses North and South.
- [ ] Each balance is the sum of its history.
- [ ] One product has no units in a warehouse, because that case must be visible.
- [ ] A second run adds nothing and does not fail.

## Not here
The real count of the first day. All names and numbers are invented.
```

The title is a result: data that explains every balance. Each check can be seen by running something. The third one brings a case that people forget, and the last part stops someone from asking Marina for her spreadsheets.

The other two may have these checks:

- **The tables exist:** an empty database receives them with one command; a repeated product code is refused; a balance below zero is refused; the service says that it is not ready while the tables are missing. Not here: any route to change data.
- **The questions are answered:** how many units of each product are in each warehouse, also when there are none; why North has this number of lamps, with one line for each change; what was sold in a month. Each result was checked by hand. Not here: charts and routes.

3. Common words to repair are "correct", "complete", "all" and "as we agreed". A good issue has a title with a result, at least one requirement ID, three to five checks that another person can repeat, one refusal or empty case among them and a limit. If none of your three issues can be finished alone, they are only one.

[Back to the lesson](../issues-and-milestones/README.md)

## Estimating and Replanning

1. The numbers are yours. An example of one line: "Slice 4, transfer: 4 to 8. High if both sides do not change together at the first try." A good table has a low and a high number on each line, a concrete problem beside the high one, tests inside the hours and empty columns for the real time. If every slice has the same range, you have not looked at them one by one yet.

2. There are 48 hours, and the five slices need 40 to 70. It fits only if almost nothing goes wrong, so do not promise it:

| Delivery on March 1 | Low | High | Fits in 48? |
|---|---:|---:|---|
| All five slices | 40 | 70 | Only with luck |
| Without 5 | 32 | 56 | Perhaps, not surely |
| Without 4 and 5 | 28 | 48 | Yes, with nothing left over |

One good proposal: promise 3, 6 and 7, and do 4 and 5 after them if there is time. Slice 3 stops the loss that started the project, 6 controls the corrections of the first count, and without 7 nobody uses anything. Until 4 exists, the shop records a withdrawal in North and an entry in South, two steps that someone can forget. Until 5 exists, products set aside stay on paper, and a seller must look at the paper before selling. Both have a cost, so Marina must accept them. Another choice between 4 and 5 can also be right, if she says which one hurts more.

This is only an exercise about cutting. In the guide, you will build all the slices, in the order of the plan.

3. An example: "Not everything will be ready on March 1. On that day you will have entries, withdrawals that never pass the stock, and corrections with the name of who made them. Transfers and products set aside may come later: until then, a transfer is recorded as a withdrawal and an entry, and products set aside stay on paper. If only one of the two can be ready in time, which one do you prefer? I will tell you in three weeks how we are doing."

A good message starts with the bad news, says what is sure, offers a choice that she can make, says when the next news comes and does not blame anyone. Record the change in `docs/plan.md` too, with the date and the reason, and keep the old plan readable.

[Back to the lesson](../estimating-and-replanning/README.md)
