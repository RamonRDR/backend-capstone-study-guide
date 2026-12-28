# Names

One name for each idea, in the code, in the database and in the API.

| Name | Meaning | Not called |
|---|---|---|
| product | A kind of thing that Lumen sells, such as a lamp model. Its `sku` never changes | item, article |
| warehouse | A place with its own count. Its `code` never changes | store, depot, location |
| balance | How many units of one product are in one warehouse now | stock, amount |
| movement | One change of a balance: positive when units enter, negative when they leave | transaction, operation |
| reason | Why a movement happened: `purchase`, `sale`, `correction` or `transfer`. A client never sends `transfer`: it comes in pairs, from the operation that moves both sides | type, kind |
| reservation | Units set aside for a customer. They stay in the balance and are not available | hold, order |
| person | Someone who logs in, with one role | account, client |
| role | What a person may do: `seller` or `manager` | group, profile |
| token | What a person receives at the login and sends with each request, for one hour | key, session |
| key | A value that the client chooses and repeats with the same request, so that the stock changes once | token |
| available | The balance minus what is set aside | free, real balance |

"Transaction" is only for the database, and "stock" is only for conversation, because Marina uses it for both the balance and the available quantity.
