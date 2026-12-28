"""Check your Stockhouse from the outside, as a client does.

Usage, with your service running:

    python practice/check.py 0.1
    python practice/check.py 0.1 --url http://127.0.0.1:9000
    python practice/check.py 0.1 --database-stopped

It needs Python only. It sends requests to your own machine and never reads or runs your code.
"""
import argparse
import http.client
import json
import sys
from urllib.parse import urlsplit

TIMEOUT = 15
LOCAL = ("127.0.0.1", "localhost", "::1")


class Unreachable(Exception):
    pass


class Client:
    """Later milestones write data, so the checker talks only to this machine."""

    def __init__(self, url):
        parts = urlsplit(url)
        if parts.scheme != "http" or parts.hostname not in LOCAL or parts.path not in ("", "/"):
            raise ValueError("the address must look like http://127.0.0.1:8000")
        self.url, self.host, self.port = url.rstrip("/"), parts.hostname, parts.port or 80

    def get(self, path):
        """Return the status and the decoded JSON body, or None when the body is not JSON."""
        connection = http.client.HTTPConnection(self.host, self.port, timeout=TIMEOUT)
        try:
            connection.request("GET", path)
            response = connection.getresponse()
            status, body = response.status, response.read()
        except (OSError, http.client.HTTPException) as error:
            raise Unreachable("no answer from %s%s: %s" % (self.url, path, type(error).__name__)) from error
        finally:
            connection.close()
        try:
            return status, json.loads(body)
        except ValueError:
            return status, None


def field(body, *names):
    """Walk through nested objects, and return None when a part is missing."""
    for name in names:
        body = body.get(name) if isinstance(body, dict) else None
    return body


def operations(client, wanted):
    """The contract at /openapi.json must name each operation and each of its statuses."""
    status, contract = client.get("/openapi.json")
    if status != 200 or not isinstance(contract, dict):
        yield "GET /openapi.json: the contract is missing"
        return
    version = client.get("/health")[1]
    if field(contract, "info", "version") != field(version, "version"):
        yield "GET /openapi.json: the version is not the one of GET /health"
    for (method, path), statuses in wanted.items():
        responses = field(contract, "paths", path, method.lower(), "responses")
        if not isinstance(responses, dict):
            yield "GET /openapi.json: %s %s is missing or has no map of responses" % (method, path)
            continue
        for code in statuses:
            if str(code) not in responses:
                yield "GET /openapi.json: %s %s does not name the status %d" % (method, path, code)


def milestone_0_1(client, database):
    status, body = client.get("/health")
    if status != 200:
        yield "GET /health: expected 200, got %d" % status
    elif field(body, "status") != "ok":
        yield 'GET /health: expected "status": "ok"'
    elif not str(field(body, "version")).startswith("0.1."):
        yield "GET /health: expected a version that starts with 0.1."
    expected = 200 if database else 503
    status, body = client.get("/ready")
    if status != expected:
        yield "GET /ready: expected %d, got %d" % (expected, status)
    elif not isinstance(field(body, "status"), str) or (field(body, "status") == "ready") != database:
        yield 'GET /ready: the "status" of the body does not match the code %d' % expected
    yield from operations(client, {("GET", "/health"): [200], ("GET", "/ready"): [200, 503]})


MILESTONES = {"0.1": milestone_0_1}


def problems(milestone, url, database=True):
    client = Client(url)
    try:
        return list(MILESTONES[milestone](client, database))
    except Unreachable as error:
        return [str(error)]


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Check your Stockhouse from the outside.")
    parser.add_argument("milestone", choices=MILESTONES)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--database-stopped", action="store_true",
                        help="expect a service that is alive and not ready")
    options = parser.parse_args(arguments)
    try:
        found = problems(options.milestone, options.url, not options.database_stopped)
    except ValueError as error:
        parser.error(str(error))
    for problem in found:
        print("problem: " + problem)
    print("Milestone %s, database %s: %d problem(s)."
          % (options.milestone, "stopped" if options.database_stopped else "running", len(found)))
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())
