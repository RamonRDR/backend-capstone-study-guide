# Names

One name for each idea, in the code, in the database and in the API.

| Name | Meaning | Not called |
|---|---|---|
| product | A kind of thing that Lumen sells, such as a lamp model. Its `sku` never changes | item, article |
| warehouse | A place with its own count. Its `code` never changes | store, depot, location |
| balance | How many units of one product are in one warehouse now | stock, amount |
| movement | One change of a balance: positive when units enter, negative when they leave | transaction, operation |
| reason | Why a movement happened: `purchase`, `sale` or `correction` | type, kind |
| reservation | Units set aside for a customer. They stay in the balance and are not available | hold, order |
| available | The balance minus what is set aside | free, real balance |

"Transaction" is only for the database, and "stock" is only for conversation, because Marina uses it for both the balance and the available quantity.
