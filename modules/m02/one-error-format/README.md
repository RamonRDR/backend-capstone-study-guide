# One Error Format

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objective

Define errors that a client can act on without reading the message text

## Prerequisites

[Resources and Operations](../resources-and-operations/README.md), with your `docs/api.md`, and the service of 0.1 ready to run.

## Concepts

The status 409 says that the request does not fit the current state. It does not say why. The screen of the seller needs to know more: are there too few units, or was the reservation already closed? In the first case it can offer the units that are left. In the second one, it must read the reservation again.

An error has two readers. A program needs a value that never changes. A person needs a sentence that helps. If there is only the sentence, the program starts to search for words in it, and breaks on the day that someone improves the text.

You do not need to invent a format. [RFC 9457](https://datatracker.ietf.org/doc/html/rfc9457) defines one for HTTP, with the media type `application/problem+json`:

| Field | For whom | What it says |
|---|---|---|
| `type` | Program | Which problem this is. It is a URI, and the client decides by it |
| `status` | Program | The same number as the HTTP status |
| `title` | Person | A short name, the same every time that this problem happens |
| `detail` | Person | What happened this time |
| Extra fields | Program | The data for the next step, such as `available` |

The RFC says that clients should not read data out of `detail`, and that they must ignore extra fields that they do not know. The cost of one format is that you must bring to it also the errors that the framework creates alone. A longer discussion is in the optional lesson [designing consistent errors](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m04/error-design/README.md).

## Examples

First, see what your service says today. Start it, and in another terminal ask for an address that does not exist, and then use a wrong method. In PowerShell, write `curl.exe`:

```bash
curl -i http://127.0.0.1:8000/products
curl -i -X POST http://127.0.0.1:8000/health
```

Now the plan for the third example of `docs/acceptance.md`: North has 25 lamps, and someone tries to withdraw 26.

```json
{
  "type": "/problems/not-enough-units",
  "title": "Not enough units",
  "status": 409,
  "detail": "25 units of LAMP-E27 are available in NORTH.",
  "available": 25
}
```

## Expected results

The answers of 0.1, shortened to the status, the type of the content and the body:

```text
HTTP/1.1 404 Not Found
content-type: application/json
{"detail":"Not Found"}

HTTP/1.1 405 Method Not Allowed
content-type: application/json
{"detail":"Method Not Allowed"}
```

This was run on Linux with PostgreSQL 17 in Docker. FastAPI wrote these bodies, and there is no `type` in them. If tomorrow `GET /products/LAMP-E99` also answered "Not Found" like this, a client could not tell a wrong address from a product that does not exist. The planned error can be used without reading any sentence: the program compares `type`, reads `available` and offers 25.

## Common errors

A different `type` for each product: it names the kind of problem, and the product goes in `detail`. One `type` called `error` for everything: the client is back to reading text. A `status` in the body that is different from the real one: nobody knows which to believe. Fifty types on the first day: create one when the client would do something different.

## Safety

The `detail` goes to the other side of the network. It explains how to correct the request, and never carries SQL, a file path or the text of an exception. Those belong in the log of the service.

## Guided activity

Add a section "Errors" to your `docs/api.md`. For each situation, decide the `type`, the status and what the client can do. Say if it needs an extra field:

1. Someone asks for the balances of `LAMP-E99`, which does not exist.
2. Someone withdraws -5 units.
3. Someone delivers a reservation that a colleague released one minute ago.

Then judge two changes: Marina asks for the `title` to be friendlier, and someone on the team wants to rename `available` to `left`. Which one breaks a client that was written correctly? Compare with the [answer](../answers/README.md#one-error-format).

## Summary

`type` and the extra fields are for the program and stay the same. `title` and `detail` are for people and may improve. Every refusal uses the same format.

## Navigation

[Guide](../../../README.md) · [Previous: Resources and Operations](../resources-and-operations/README.md) · [Next: Contract and Compatibility](../contract-and-compatibility/README.md)
