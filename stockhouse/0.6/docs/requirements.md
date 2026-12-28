# Requirements

The client is Lumen Supplies, a fictional company. The manager, Marina, answered these questions after her first message.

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

## What the service does

| ID | Requirement | From sentence |
|---|---|---|
| R1 | Record products and warehouses, with a code that never repeats | 1 |
| R2 | Say how many units of each product are in each warehouse | 2 |
| R3 | Record entries and withdrawals, and never let a balance go below zero | 3 |
| R4 | Move units between warehouses: both sides change, or neither does | 4 |
| R5 | Set units aside for a customer, and release or deliver them later | 5 |
| R6 | Let only a manager correct a balance, and record who did it | 6 |
| R7 | Explain every balance with its history | 3 and 6 |

## How well it does it

| ID | Requirement | How it is checked |
|---|---|---|
| Q1 | With 20 simultaneous withdrawals of 1 unit and 5 units in stock, exactly 5 succeed | An automated test |
| Q2 | A repeated request changes the stock once | An automated test |
| Q3 | Someone new starts the service in 15 minutes with the README | A person who never saw the project tries it |
| Q4 | After a stop of the database, the service works again without a restart | An automated test |

## Left out of version 1.0

| What | Why | When to look at it again |
|---|---|---|
| App and charts | The decision behind them is what to buy, and a list answers it | After the first month of use |
| Boxes "on the way" | Marina does not need it, and it would make a transfer two steps | If a transfer starts to take days |
| Automatic release of products set aside | A seller does it by hand today | If forgotten reservations block sales |
| Prices, customers and invoices | Nobody asked for them | With a new request |
| "Never fails" | One hour on paper is acceptable, so one server is enough | If the cost of one hour changes |
