# 0006. Passwords with scrypt and tokens in the database

**Status:** accepted, 2026-12-28

## Context

R6 needs to know who is calling. The passwords must survive a copy of the database, and a person who leaves the shop must lose the access on the same day. There is one service and one database.

## Options for the password

1. A fast hash, such as SHA-256. A stolen table is guessed quickly.
2. Argon2id, the first choice of the OWASP guide. It needs one more dependency.
3. scrypt, which comes with Python and which the same guide accepts when Argon2id is not available.

## Options for the token

1. A signed token that carries the role, such as a JWT. The service does not ask the database, but it needs a signing key to protect and change, and a token stays valid until it expires.
2. A random value, kept in a table only as a hash.

## Decision

Option 3 for the password, with 16 MiB, 8 and 5, one of the settings of that guide. Option 2 for the token, valid for one hour.

## Consequences

Each request makes one more short query, and in exchange a disabled person or a new role counts at once. There is no signing key to lose. A login takes a noticeable part of a second and 16 MiB, so many logins at the same time are a cost to limit later. If a second service needs to recognize the same people, look at signed tokens again. Changing the numbers of scrypt needs a way to recognize the old hashes, because today they are not kept beside them.
