# Decisions

One page each, never deleted. When a decision changes, the new page says which one it replaces.

- [0001. Dependencies go in one direction](0001-one-direction-between-layers.md)
- [0002. Keep the balance beside its history](0002-balance-beside-its-history.md)
- [0003. Ready means that the tables are there](0003-ready-means-the-tables-are-there.md)
- [0004. Lock the balance before reading it](0004-lock-the-balance-before-reading-it.md)
- [0005. The client names a request that it may repeat](0005-the-client-names-a-request-that-it-may-repeat.md)
- [0006. Passwords with scrypt and tokens in the database](0006-passwords-with-scrypt-and-tokens-in-the-database.md)
- [0007. One database for the suite, cleaned before each test](0007-one-database-for-the-suite.md)
- [0008. Migrate once, before the new version starts](0008-migrate-once-before-the-new-version.md)
- [0009. Strict rules unless someone asks for practice](0009-strict-unless-someone-asks-for-practice.md)
- [0010. One line for each request, without the values](0010-one-line-for-each-request.md)

# Small choices

## A transfer has a reason of its own

- Other option: a sale in one warehouse and a purchase in the other.
- Reason: the report of what was sold would count boxes that never left the shop.

## A correction also respects the units set aside

- Other option: accept it, and let the available quantity go below zero.
- Reason: when lamps are missing, someone must decide which customer waits. Release a reservation first, then correct.

## Old movements have no author

- Other option: a user called "unknown", so that the column is never empty.
- Reason: an invented author looks like a fact. The code always writes the author, and an empty value says "before 0.4".
