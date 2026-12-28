# M02: Answers

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Naming the Domain

1. This is one good page, and the next lessons use its names. If you chose others, exchange them now, because it is the cheapest day to do it:

| Name | Meaning | Not called |
|---|---|---|
| `product` | A kind of thing that Lumen sells. Its `sku` never changes | `item`, `article` |
| `warehouse` | A place with its own count. Its `code` never changes | `store`, `depot` |
| `movement` | One change of a balance: positive when units enter, negative when they leave | `transaction`, `operation` |
| `reason` | Why the movement happened: `purchase`, `sale` or `correction` | `type`, `kind` |
| `reservation` | Units set aside for a customer. They stay in the balance and are not available | `hold`, `order` |

2. The corrections:

- **a.** Two words for one idea. Use `warehouse` in both.
- **b.** One word for two ideas. The column is the balance, 25, and the error shows what can still be sold, 5. The names are `balances.quantity` and `available`.
- **c.** It is fine: the same word in both places.
- **d.** One word for two ideas: the code of Lumen and the code of the supplier. The `sku` never changes. If the supplier's code is needed one day, it gets its own name.

A good page has one sentence for each name that Marina could confirm, no two rows with the same meaning, the refused names, and nothing that no requirement uses. The English version of the guide is in [domain.md](../../../stockhouse/0.2/docs/domain.md).

[Back to the lesson](../naming-the-domain/README.md)

## Layers and Dependencies

1. It notices: `settings.py` fails, with `app.database` in the list.
2. It notices. `ast.walk` visits the whole file, also the inside of functions, so hiding an import does not help.
3. It does not notice, and all 13 tests pass. In `from app import database`, the module is `app`, and `database` is only the imported name. The function records the first and ignores the second. The repair is one more line, after `found.add(node.module)`:

```python
            found.update(f"{node.module}.{alias.name}" for alias in node.names)
```

Now the third change fails, and your real code passes:

```text
E       AssertionError: assert ['app.database'] == []
1 failed, 12 passed in 0.19s
13 passed in 0.19s
```

Keep this line. In M03 you will add a file and its rule to the list, and the rest of the test stays as it is.

The last question: no. The route would use the database without importing anything, so the test passes and the rule is broken in spirit. A check of imports finds the common accident, not every case. The rest is for the person who reviews the change. A good commit message is "test: check the direction of the imports".

[Back to the lesson](../layers-and-dependencies/README.md)

## Choosing Between Options

One good comparison:

| Requirement | A. Subtract at once | B. Record a reservation |
|---|---|---|
| R2, units in each warehouse | Says 5, and someone who counts the shelf finds 25 | Says 25, as on the shelf |
| R3, never below zero | Simple: compare with one number | The sale must also look at the open reservations |
| R5, release or deliver | Something else must remember that these 20 are waiting | The reservation remembers |
| R7, explain with the history | Shows -20 and +20 for lamps that never moved | Shows only what really entered or left |
| Cost of changing later | High: you must find which old lines were reservations | Low: the reservations are already separate |

The guide chooses B, and your `docs/domain.md` already says so: reserved units stay in the balance and are not available. What it makes harder: every withdrawal must remember the reservations. If one forgets, it sells lamps that were promised. Remember this in the last lesson of the module.

Your answer is good if each cell says a fact about Stockhouse and not only "good" or "bad", if A received its real advantage in R3, and if you wrote the price of your choice. Choosing A with these facts on the page is possible. Choosing it without the row R7 is not.

[Back to the lesson](../choosing-between-options/README.md)

## Decision Records

1. An example of the content, which the guide has in English in [0002](../../../stockhouse/0.2/docs/decisions/0002-balance-beside-its-history.md):

- **Context:** R2 asks for the balance at every sale, R7 asks for its explanation, and Q1 needs something that a transaction can lock.
- **Options:** only the balance, fast and without explanation; only the history, which cannot disagree with itself, but is slower to read each month and has no row to lock; both, changed in the same transaction.
- **Decision:** both. The history is the truth, and the balance is its sum, kept ready.
- **Consequences:** the two can disagree, so a query looks for it. Nobody edits a movement: a mistake gets a new one, with the reason `correction`.

Your page is good if someone who was not there can say what you refused and why, if it cites requirements by number, if it names at least one bad consequence and if it fits on one screen or two.

2. Four places change, in the same pull request or commit:

- A new page 0009, with the new context: three people and 700 lines. It says that it replaces 0001.
- In page 0001, only the status: replaced by 0009. Its reasons stay, because they were right for that day.
- The index gets one more line.
- `tests/test_layers.py` gets the new rule. A test that still checks the old decision would fail, or worse, check nothing.

[Back to the lesson](../decision-records/README.md)

## Resources and Operations

The operations of the guide, besides `/health` and `/ready`, which already exist:

| Operation | Success | Refusals |
|---|---|---|
| `GET /products` | 200 | |
| `GET /products/{sku}/balances` | 200 | 404 |
| `GET /products/{sku}/movements` | 200 | 404 |
| `POST /movements` | 201 | 404, 409, 422 |
| `POST /transfers` | 201 | 404, 409, 422 |
| `POST /reservations` | 201 | 404, 409, 422 |
| `POST /reservations/{id}/release` | 200 | 404, 409 |
| `POST /reservations/{id}/deliver` | 200 | 404, 409 |

The choices behind the table:

- A product without units in any warehouse is a 200 with nothing to add up. A code that does not exist is a 404. They are different facts.
- The transfer is one operation. If the client sent two movements and lost the network after the first, 10 lamps would vanish, and R4 says that both sides change or neither does.
- Release and deliver are actions with a name, because a reservation can end in two ways. `DELETE` would not say which one, and the record must stay. The 409 is for a reservation that was already closed.
- The correction needs no new operation. It is a movement with the reason `correction`, and M05 limits who may send it.

Your table is good if each requirement from R2 to R7 points to an operation, if every operation comes from a requirement, and if no client has to calculate a balance.

[Back to the lesson](../resources-and-operations/README.md)

## One Error Format

With the error of the example, the guide has four types:

| Case | `type` | Status | What the client can do |
|---|---|---:|---|
| 1 | `/problems/not-found` | 404 | Check the code |
| 2 | `/problems/invalid-request` | 422 | Correct the fields listed in `errors` |
| 3 | `/problems/reservation-closed` | 409 | Read the reservation again |
| Example | `/problems/not-enough-units` | 409 | Offer the quantity in `available` |

Case 2 needs an extra field, `errors`, with the name of each wrong field, because a form must mark the right box. Cases 1 and 3 need none: the client already knows which code it sent. The example and case 3 share the status 409 and ask for different steps, and this is why the status alone is not enough.

The friendlier `title` breaks nobody who followed the contract, if your page says that the texts may change. Write this sentence there. Renaming `available` breaks every client that reads it, even though a person would understand both words.

Your section is good if a program can choose its next step in each case without reading a sentence. The types of the guide start with `/`, and that is allowed. The RFC recommends a complete address when possible, and it does not need to open a page.

[Back to the lesson](../one-error-format/README.md)

## Contract and Compatibility

1. Compatible. The old client ignores the field.
2. Compatible. The old client does not send it, and that remains valid.
3. Breaking. The same request that worked yesterday now gets 422.
4. Breaking, and hard to see: the format is identical and the status is 200, but a client that adds up the lines gets a wrong balance. This is why a list that will grow needs its limit from the first version.
5. It depends on what the contract said. The status 409 was already announced for this operation. If the page tells clients to treat an unknown `type` by its status, it is compatible. If the page says that the list of types is complete, it is breaking.

One good section: "New operations, new optional fields and new fields in an answer are compatible. Clients ignore what they do not know, and treat an unknown `type` by its status. Removing, renaming, requiring or giving another meaning is breaking. Before 1.0, a breaking change gets a line in the changelog. After 1.0, it goes to `/v2`, beside the old address."

For change 3, first ask if it must be required. Often the server can accept a missing note and record that it is missing, which breaks nobody. If it must, the required field goes only to `/v2`, and the old address continues without it for a time that you announce.

[Back to the lesson](../contract-and-compatibility/README.md)

## Reviewing the Design

1. The walk, with the steps as they were written:

| Example | Result of the steps | As expected? |
|---|---|---|
| Withdraw 10 from 25 | 201, balance 15, one line of -10 | Yes |
| Withdraw 25 from 25 | 201, balance 0, because 25 is not greater than 25 | Yes |
| Withdraw 26 from 25 | 409, available 25, nothing changes | Yes |
| Withdraw 10 from 25, with 20 set aside | 201, balance 15, and 20 units are promised | No: it must be refused, with 5 available |
| Withdraw 0 or -5 | 422, nothing changes | Yes |
| 20 sellers, 5 lamps | One at a time because of the lock: 5 accepted, 15 refused, balance 0 | Yes |

2. The fourth one. Step 4 compares with the balance, and it must compare with what is available. The answer was in `docs/domain.md`: units set aside stay in the balance and are not available. Three examples passed before it, so a review that stops at the first successes finds nothing. The corrected steps:

```text
3. Lock the row of the balance and read it. Add up the open reservations of
   this product in this warehouse. Available is the balance minus that sum.
4. If the quantity is greater than what is available: 409, not-enough-units,
   with that number in the field "available".
```

3. It must lock the same row of the balance before it checks what is available. Then one of the two waits, and sees the result of the other. If the sale is first, 15 are left and setting 20 aside is refused. If the reservation is first, 5 are available and the sale is refused. Without the same lock, both read 25 and both pass, which is the problem of Marina again with another name. M04 shows how to write the lock and proves it with a test.

Your review is good if each example has a state before and after with numbers, if every hole became a written sentence or an open question with a moment, and if someone else could repeat the walk with your pages only.

[Back to the lesson](../reviewing-the-design/README.md)
