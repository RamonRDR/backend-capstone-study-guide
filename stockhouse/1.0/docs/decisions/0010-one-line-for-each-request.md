# 0010. One line for each request, without the values

**Status:** accepted, 2026-12-28

## Context

Someone says "it failed this morning". The log of the server had the whole address of each request, where a token once appeared, and nothing that joined a failure to its request.

## Options

1. Keep the log of uvicorn. It costs nothing, repeats every value of the address and does not know who called.
2. Send the logs to a tool that collects and searches. It is good for many services, and here there is one.
3. Write one line of JSON for each request, with a number that the answer also carries.

## Decision

Option 3. The line has the pattern of the route and not the address, and the number of the person and not the name. The service creates the number of the request. A number that comes from outside could repeat, or be written to confuse.

## Consequences

"Which reservation was it?" has no answer in the log. The answer is in the database, with the time and the person. The message of an unexpected error does not appear either, only its type and the lines of our code, so some defects need to be reproduced. Successful checks of `/health` and `/ready` are not written.
