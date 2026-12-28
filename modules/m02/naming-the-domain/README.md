# Naming the Domain

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Choose one name for each idea of the business and use it in code, database and API

## Prerequisites

[Estimating and Replanning](../../m01/estimating-and-replanning/README.md), with your documents in `my-stockhouse/docs/`.

## Concepts

Before you draw tables or addresses, look at the words. The same word goes into the code, the database, the API and the conversation with Marina. If each place uses a different one, everybody translates all the time, and a wrong translation becomes a defect.

Two problems appear in almost every project:

- **Two words for one idea.** The table says `products` and the API says `items`. Someone new asks what the difference is, and there is none.
- **One word for two ideas.** This one is worse, because nobody asks. Two people agree on a sentence and leave with different numbers.

The cure is one page, `docs/domain.md`, with three columns: the name, what it means in one sentence, and the names that you will not use. The third column prevents the most arguments. The page costs a little care: when a name changes, it changes everywhere in the same commit.

## Examples

Marina calls the warehouse and asks: "how much stock of the lamp do we have?" On the shelf of North there are 25 lamps, and 20 of them are set aside for a customer.

| Who answers | What they understood | Number |
|---|---|---:|
| The person who counts the shelf | Everything that is in the warehouse | 25 |
| The seller | What can still be sold | 5 |

## Expected results

Both answers are right, and one of them causes a wrong sale. So "stock" stays in conversation only, and the project gets two names:

| Name | Meaning | Not called |
|---|---|---|
| `balance` | How many units of one product are in one warehouse now | `stock`, `amount` |
| `available` | The balance minus what is set aside | `free` |

The code of this guide is in English. If your client speaks another language, keep their word beside the name, so that nobody has to guess the pair.

## Common errors

Choosing names from the technology: "record" and "data" say nothing about lamps. Writing a page with 40 words: name only what the requirements use. Using "transaction" for an entry of lamps: in this project the word belongs to the database, and mixing the two makes M04 very hard to read.

## Safety

Names appear in addresses, errors and logs. Do not build a code from personal data, such as a reservation named after the customer. Use a code or a number that means nothing outside the system.

## Guided activity

1. Read your `docs/requirements.md` and write `docs/domain.md`, with the three columns. Besides `balance` and `available`, you need names for: the thing that is sold, the place, one change of a balance, why the change happened, and units set aside.
2. Someone on the team sent the names below. For each line, say which of the two problems it has, or that it is fine, and write the correction.

```text
a. table: warehouses        address: /depots
b. column: balances.stock   error field: "stock": 5
c. table: movements         address: /movements
d. "The sku of a lamp changes when the supplier changes."
```

Compare with the [answer](../answers/README.md#naming-the-domain).

## Summary

One name for each idea, and one idea for each name. Write the page before the tables and the addresses, and include the names that you refuse.

## Navigation

[Guide](../../../README.md) · [Next: Layers and Dependencies](../layers-and-dependencies/README.md)
