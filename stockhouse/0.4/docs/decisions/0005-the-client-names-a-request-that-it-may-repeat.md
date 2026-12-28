# 0005. The client names a request that it may repeat

**Status:** accepted, 2026-12-28

## Context

A seller sends a sale, and the network drops before the answer. The service cannot know whether a second equal request is a repetition or another customer who also wants 10 lamps. Q2 asks that a repetition changes the stock once.

## Options

1. Treat two equal requests in the same minute as one. It guesses, and it loses real sales.
2. Let the client send the number of the movement. The client would have to choose numbers that nobody else uses.
3. An optional header, `Idempotency-Key`, whose value and answer are saved in the same transaction as the change.
4. The same header, required.

## Decision

Option 3. The header is known from other APIs, and the primary key of the table decides which request came first, also when both arrive together. It is optional so that a person with `curl` can use the service, and the contract says who needs it.

## Consequences

A client that does not send the key has no protection. The table grows with each key: rows older than a few days can be deleted, because nobody repeats a request after so long, and today that is done by hand. A refused request leaves no key, so its repetition is decided again with the stock of that moment.
