# Who may do what

There are two roles. A manager may do everything that a seller does.

| Operation | Nobody logged in | Seller | Manager | Decided by |
|---|---|---|---|---|
| `GET /health`, `GET /ready` | Yes | Yes | Yes | The team: whoever watches the service has no password |
| `POST /login` | Yes | Yes | Yes | The team |
| `POST /logout` | No | Yes | Yes | The team |
| Read products, balances, movements and reservations | No | Yes | Yes | Marina |
| See who did each movement | No | No | Yes | Marina: a seller does not need to see who corrected |
| Record a purchase or a sale | No | Yes | Yes | Marina |
| Record a correction | No | No | Yes | Marina: only managers (R6) |
| Move units between warehouses | No | Yes | Yes | Marina |
| Set units aside | No | Yes | Yes | Marina |
| Release or deliver a reservation of someone else | No | Yes | Yes | Marina, asked later |
| Add a product or a warehouse | No | No | Yes | Marina, asked later |
| Add or disable a person | No | No | No | The team: only with `python -m app.users`, on the machine of the service |

## Asked later

The table showed two cases that nobody had decided.

| Question | Answer |
|---|---|
| Who may add a product? | Only managers. Two sellers would create the same lamp twice. |
| May a seller deliver what another seller set aside? | Yes. The customer does not choose who is at the counter. |
