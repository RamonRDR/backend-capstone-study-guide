# Security review of 0.4

Reviewed on 2026-12-28, with one question for each line: what would someone gain, and what stops them today?

## Protected, with a test

| Risk | What stops it |
|---|---|
| Changing the stock without a login | Every route of the private router asks for a token, and a test tries each operation of the contract |
| A seller hides a loss with a correction | The rule of the role, and the author of each movement |
| Someone copies the database | Passwords are kept with scrypt and a salt, tokens only as a hash |
| A stolen token | It stops after one hour, at the logout, or when the person is disabled |
| Finding out which users exist | The same answer, after the same work, for a wrong user and a wrong password |
| Huge or strange values | Limits of size, range and characters. Unknown fields are refused |
| Details of the service in an error | One format for every refusal, without SQL, paths or the value that was sent |
| The hash of a password in a log | An error of the database does not show the values of the statement |

## Open, in order of risk

| Risk | Today | Before what must it be solved |
|---|---|---|
| Guessing passwords without a limit | Each guess costs time and 16 MiB, and nothing counts them. Sixty at once took the memory of the service to 940 MB in one measurement, and made a small request wait two seconds | Before anyone outside the shop reaches the service |
| The traffic is not encrypted | The service speaks HTTP and is only for this machine | Before it leaves this machine: a proxy with HTTPS in front of it |
| The sample people have a public password | `python -m app.seed` creates them, and it is only for practice | Before real data: never run it there, or disable both |
| The balance has a limit in the column | About two thousand purchases of a million units would pass it, and the service would answer 500 | When a product gets near it |
| A person added with a capital letter can never log in | `python -m app.users add Bruno seller` accepts the name, and the login does not. No door opens | Before someone outside the team adds people |
| The contract is public at `/openapi.json` and `/docs` | It shows which operations exist, and no data | Accepted: the protection does not depend on hiding it |
