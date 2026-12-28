"""Check your Stockhouse from the outside, as a client does.

Usage, with your service running:

    python practice/check.py 0.1
    python practice/check.py 0.1 --url http://127.0.0.1:9000
    python practice/check.py 0.1 --database-stopped
    python practice/check.py 0.2 --database-empty

It needs Python only. It sends requests to your own machine and never reads or runs your code.
From 0.3 on it also records data: one product with a code such as CHECK-4F2A91C0 each time, in the
warehouses CHECK-A and CHECK-B. It never changes your other products.
From 0.4 on it logs in as marina and ana, the sample people that python -m app.seed creates.
"""
import argparse
import http.client
import json
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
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
        self.token = self.number = None
        self.url, self.host, self.port = url.rstrip("/"), parts.hostname, parts.port or 80

    def get(self, path):
        return self.send("GET", path)

    def post(self, path, body=None, **headers):
        return self.send("POST", path, body, headers)

    def send(self, method, path, body=None, headers=None):
        """Return the status and the decoded JSON body, or None when the body is not JSON."""
        data = None if body is None else json.dumps(body)
        headers = {name.replace("_", "-"): value for name, value in (headers or {}).items()}
        if self.token:
            headers.setdefault("Authorization", "Bearer " + self.token)
        if data is not None:
            headers["Content-Type"] = "application/json"
        connection = http.client.HTTPConnection(self.host, self.port, timeout=TIMEOUT)
        try:
            connection.request(method, path, data, headers)
            response = connection.getresponse()
            status, body = response.status, response.read()
            self.number = response.getheader("X-Request-ID")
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


def alive(client, version):
    status, body = client.get("/health")
    if status != 200:
        yield "GET /health: expected 200, got %d" % status
    elif field(body, "status") != "ok":
        yield 'GET /health: expected "status": "ok"'
    elif not str(field(body, "version")).startswith(version):
        yield "GET /health: expected a version that starts with " + version


def milestone_0_1(client, database):
    yield from alive(client, "0.1.")
    expected = 200 if database == "running" else 503
    status, body = client.get("/ready")
    if status != expected:
        yield "GET /ready: expected %d, got %d" % (expected, status)
    elif not isinstance(field(body, "status"), str) or (field(body, "status") == "ready") != (expected == 200):
        yield 'GET /ready: the "status" of the body does not match the code %d' % expected
    yield from operations(client, {("GET", "/health"): [200], ("GET", "/ready"): [200, 503]})


READINESS = {"running": (200, "ready"), "empty": (503, "database not migrated"), "stopped": (503, "database unavailable")}


def ready(client, database):
    expected, text = READINESS[database]
    status, body = client.get("/ready")
    if status != expected:
        yield "GET /ready: expected %d, got %d" % (expected, status)
    elif field(body, "status") != text:
        yield 'GET /ready: expected "status": "%s"' % text


def milestone_0_2(client, database):
    yield from alive(client, "0.2.")
    yield from ready(client, database)
    yield from operations(client, {("GET", "/health"): [200], ("GET", "/ready"): [200, 503]})


CONTRACT_0_3 = {
    ("GET", "/health"): [200], ("GET", "/ready"): [200, 503],
    ("POST", "/products"): [201, 409, 422], ("POST", "/warehouses"): [201, 409, 422],
    ("GET", "/products"): [200, 422],
    ("GET", "/products/{sku}/balances"): [200, 404], ("GET", "/products/{sku}/movements"): [200, 404, 422],
    ("POST", "/movements"): [201, 404, 409, 422], ("POST", "/transfers"): [201, 404, 409, 422],
    ("POST", "/reservations"): [201, 404, 409, 422], ("GET", "/reservations/{id}"): [200, 404],
    ("POST", "/reservations/{id}/release"): [200, 404, 409], ("POST", "/reservations/{id}/deliver"): [200, 404, 409],
}


class Shop:
    """One new product in two warehouses, and the answers that the acceptance examples expect."""

    def __init__(self, client):
        self.client, self.sku = client, "CHECK-" + uuid.uuid4().hex[:8].upper()

    def expect(self, label, answer, status, **fields):
        """Yield one problem at most: the wrong status, or the first wrong field."""
        found, body = answer
        if found != status:
            yield "%s: expected %d, got %d" % (label, status, found)
            return
        for name, value in fields.items():
            if field(body, name) != value:
                yield "%s: expected %s to be %s, got %s" % (label, json.dumps(name), json.dumps(value), json.dumps(field(body, name)))
                return

    def move(self, reason, quantity, warehouse="CHECK-A", **headers):
        body = {"sku": self.sku, "warehouse": warehouse, "reason": reason, "quantity": quantity}
        return self.client.post("/movements", body, **headers)

    def transfer(self, quantity, destination="CHECK-B"):
        return self.client.post("/transfers", {"sku": self.sku, "origin": "CHECK-A", "destination": destination, "quantity": quantity})

    def reserve(self, quantity):
        body = {"sku": self.sku, "warehouse": "CHECK-A", "quantity": quantity, "reference": "CHECK"}
        return self.client.post("/reservations", body)

    def units(self, label, first, second):
        """Compare quantity and available in the two warehouses."""
        lines = field(self.client.get("/products/%s/balances" % self.sku)[1], "balances")
        found = {field(line, "warehouse"): (field(line, "quantity"), field(line, "available"))
                 for line in (lines if isinstance(lines, list) else [])}
        for warehouse, expected in (("CHECK-A", first), ("CHECK-B", second)):
            if found.get(warehouse) != expected:
                yield "%s: expected %d units and %d available in %s, got %s" % (
                    (label,) + expected + (warehouse, "%s and %s" % found.get(warehouse, (None, None))))
                return

    def history(self, limit=100):
        """Every movement, page by page. A service that repeats pages forever stops at 20 pages."""
        lines, after = [], None
        for _ in range(20):
            path = "/products/%s/movements?limit=%d" % (self.sku, limit)
            page = self.client.get(path if after is None else "%s&after=%s" % (path, after))[1]
            items, after = field(page, "items"), field(page, "next")
            lines += items if isinstance(items, list) else []
            if after is None:
                break
        return lines


def stock_rules(client):
    """The acceptance examples of docs/acceptance.md, in an order in which each one uses the state of the last."""
    shop = Shop(client)
    expect, move = shop.expect, shop.move
    for code in ("CHECK-A", "CHECK-B"):
        status, _ = client.post("/warehouses", {"code": code, "name": "Used by practice/check.py"})
        if status not in (201, 409):
            yield "POST /warehouses: expected 201 or 409, got %d" % status
            return
    first = list(expect("POST /products, a new code", client.post("/products", {"sku": shop.sku, "name": "Checked"}), 201))
    if first:
        yield from first  # without a product, everything below would repeat the same problem
        return
    yield from expect("POST /products, the same code again", client.post("/products", {"sku": shop.sku, "name": "Again"}),
                      409, type="/problems/already-exists")
    yield from expect("a purchase of 40", move("purchase", 40), 201, balance=40)
    yield from expect("a correction of -3", move("correction", -3), 201, balance=37)
    yield from expect("a sale of 12", move("sale", 12), 201, balance=25)
    yield from expect("a sale of 26 with 25 available", move("sale", 26), 409, type="/problems/not-enough-units", available=25)
    yield from expect("a sale of -5", move("sale", -5), 422, type="/problems/invalid-request")
    yield from expect("a sale from an unknown warehouse", move("sale", 1, "CHECK-Z"), 404, type="/problems/not-found")
    yield from shop.units("after the refused sales", (25, 25), (0, 0))

    yield from expect("a transfer of 10", shop.transfer(10), 201, origin_balance=15, destination_balance=10)
    yield from expect("a transfer of 16 with 15 available", shop.transfer(16), 409, type="/problems/not-enough-units", available=15)
    yield from expect("a transfer to an unknown warehouse", shop.transfer(1, "CHECK-Z"), 404, type="/problems/not-found")
    yield from shop.units("after the transfers", (15, 15), (10, 10))

    answer = shop.reserve(10)
    yield from expect("10 units set aside", answer, 201, state="open")
    yield from shop.units("with 10 units set aside", (15, 5), (10, 10))
    yield from expect("a sale of 6 with 5 available", move("sale", 6), 409, type="/problems/not-enough-units", available=5)
    delivery = "/reservations/%s/deliver" % field(answer[1], "id")
    yield from expect("a delivery", client.post(delivery), 200, state="delivered")
    yield from expect("the same delivery again", client.post(delivery), 409, type="/problems/reservation-closed", state="delivered")
    yield from shop.units("after the delivery", (5, 5), (10, 10))
    released = "/reservations/%s/release" % field(shop.reserve(5)[1], "id")
    yield from expect("a release", client.post(released), 200, state="released")
    yield from shop.units("after the release", (5, 5), (10, 10))

    key = uuid.uuid4().hex
    answers = [move("purchase", 5, Idempotency_Key=key) for _ in range(2)]
    if [status for status, _ in answers] != [201, 201] or answers[0][1] != answers[1][1]:
        yield "the same key twice: expected the same answer, with 201"
    yield from expect("the same key for another request", move("purchase", 6, Idempotency_Key=key), 422, type="/problems/key-reused")
    yield from shop.units("after the repeated request", (10, 10), (10, 10))

    with ThreadPoolExecutor(30) as pool:
        codes = [status for status, _ in pool.map(lambda _: move("sale", 1), range(30))]
    if (codes.count(201), codes.count(409)) != (10, 20):
        yield "30 simultaneous sales with 10 units: expected 10 accepted and 20 refused"
        return  # the numbers below would depend on the luck of this run
    yield from shop.units("after the simultaneous sales", (0, 0), (10, 10))

    changes = [(field(line, "warehouse"), field(line, "change")) for line in shop.history()]
    for warehouse, balance in (("CHECK-A", 0), ("CHECK-B", 10)):
        total = sum(change for place, change in changes if place == warehouse and isinstance(change, int))
        if total != balance:
            yield "the history of %s adds up to %d, and the balance is %d" % (warehouse, total, balance)
    if [(field(line, "warehouse"), field(line, "change")) for line in shop.history(limit=3)] != changes:
        yield "GET /products/{sku}/movements: the pages repeat or lose movements"


def milestone_0_3(client, database):
    yield from alive(client, "0.3.")
    yield from ready(client, database)
    yield from operations(client, CONTRACT_0_3)
    if database == "running":
        yield from stock_rules(client)
    elif database == "stopped":
        yield from Shop(client).expect("GET /products without the database", client.get("/products"), 503, type="/problems/unavailable")


PASSWORD = "practice-only"  # public on purpose, and only for the sample people
LOGIN = {("POST", "/login"): [200, 401, 422], ("POST", "/logout"): [204, 401]}
NO_ID = "2147483647"  # the largest number of the column, which no row here ever reaches
OPEN = [("GET", "/health"), ("GET", "/ready"), ("POST", "/login")]
CONTRACT_0_4 = {operation: statuses if operation in OPEN else statuses + [401]
                for operation, statuses in (CONTRACT_0_3 | LOGIN).items()}
for only_managers in (("POST", "/products"), ("POST", "/warehouses"), ("POST", "/movements")):
    CONTRACT_0_4[only_managers] = CONTRACT_0_4[only_managers] + [403]


def closed_operations(client):
    """Without a token, every operation of the running contract must refuse, also one that this file does not know."""
    paths = field(client.get("/openapi.json")[1], "paths")
    for path, methods in (paths if isinstance(paths, dict) else {}).items():
        for method in (methods if isinstance(methods, dict) else {}):
            method = method.upper()
            if method in ("GET", "POST", "PUT", "PATCH", "DELETE") and (method, path) not in OPEN:
                status = client.send(method, path.replace("{sku}", "CHECK").replace("{id}", NO_ID))[0]
                if status != 401:
                    yield "%s %s without a token: expected 401, got %d" % (method, path, status)


def log_in(client, username, role):
    """Yield the problem, or keep the token in client.token."""
    label = "POST /login as %s" % username
    status, body = client.post("/login", {"username": username, "password": PASSWORD})
    if status != 200 or field(body, "role") != role or not isinstance(field(body, "token"), str):
        yield label + ": expected 200 with a token and the role %s, got %d. Did you run python -m app.seed?" % (role, status)
    else:
        client.token = body["token"]


def access_rules(client, seller):
    """The table of docs/roles.md. The first client is a manager, and the second one is a seller."""
    shop, theirs = Shop(client), Shop(seller)
    theirs.sku = shop.sku
    expect = shop.expect
    yield from expect("a wrong password", client.post("/login", {"username": "ana", "password": "wrong"}, Authorization=""),
                      401, type="/problems/not-authenticated")
    yield from expect("a seller adds a product", seller.post("/products", {"sku": shop.sku, "name": "Checked"}),
                      403, type="/problems/not-allowed")
    yield from expect("a manager adds a product", client.post("/products", {"sku": shop.sku, "name": "Checked"}), 201)
    yield from expect("a seller buys 5", theirs.move("purchase", 5), 201, balance=5)
    yield from expect("a seller corrects", theirs.move("correction", -1), 403, type="/problems/not-allowed")
    yield from expect("a manager corrects", shop.move("correction", -1), 201, balance=4)
    if [field(line, "by") for line in shop.history()] != ["marina", "ana"]:
        yield "the history for a manager: expected the names marina and ana"
    if any(field(line, "by") for line in theirs.history()):
        yield "the history for a seller shows who did each movement"
    yield from expect("an unknown field", client.post("/movements", {
        "sku": shop.sku, "warehouse": "CHECK-A", "reason": "sale", "quantity": 1, "discount": 5}), 422, type="/problems/invalid-request")
    yield from expect("a quantity with 13 digits", shop.move("purchase", 10**12), 422, type="/problems/invalid-request")
    yield from expect("a body of 20000 characters", client.post("/login", {"username": "a" * 20000, "password": "x"}),
                      413, type="/problems/too-large")
    status, _ = seller.post("/logout")
    if status != 204:
        yield "POST /logout: expected 204, got %d" % status
    yield from expect("a token after the logout", seller.get("/products"), 401, type="/problems/not-authenticated")


def milestone_0_4(client, database, version="0.4."):
    yield from alive(client, version)
    yield from ready(client, database)
    yield from operations(client, CONTRACT_0_4)
    if database == "running":
        yield from closed_operations(client)
        seller = Client(client.url)
        refused = [*log_in(client, "marina", "manager"), *log_in(seller, "ana", "seller")]
        yield from refused
        if not refused:
            yield from stock_rules(client)
            yield from access_rules(client, seller)
    elif database == "stopped":
        answer = client.post("/login", {"username": "ana", "password": PASSWORD})
        yield from Shop(client).expect("POST /login without the database", answer, 503, type="/problems/unavailable")


def milestone_0_5(client, database):
    """The service is the one of 0.4. What is new in 0.5 is its suite, and tools/judge.py judges it."""
    yield from milestone_0_4(client, database, "0.5.")


def milestone_0_6(client, database):
    """The API is the one of 0.5. What is new in 0.6 is how it is delivered, and docker compose shows it."""
    yield from milestone_0_4(client, database, "0.6.")


def numbers(client):
    """Every answer, also a refusal, has a number of its own, chosen by the service."""
    found = []
    for path in ("/health", "/health", "/no-such-address", "/products"):
        client.send("GET", path, headers={"X-Request-ID": "chosen", "Authorization": ""})
        if not client.number:
            yield "GET %s: the header X-Request-ID is missing" % path
        found.append(client.number)
    if "chosen" in found or len(set(found) - {None}) < len(found) - found.count(None):
        yield "X-Request-ID: expected a new number in each answer, chosen by the service"


def milestone_1_0(client, database):
    yield from milestone_0_4(client, database, "1.0.")
    yield from numbers(client)


# The check of each milestone, and the states of the database that it knows.
MILESTONES = {
    "0.1": (milestone_0_1, ("running", "stopped")),
    "0.2": (milestone_0_2, ("running", "empty", "stopped")),
    "0.3": (milestone_0_3, ("running", "empty", "stopped")),
    "0.4": (milestone_0_4, ("running", "empty", "stopped")),
    "0.5": (milestone_0_5, ("running", "empty", "stopped")),
    "0.6": (milestone_0_6, ("running", "empty", "stopped")),
    "1.0": (milestone_1_0, ("running", "empty", "stopped")),
}


def problems(milestone, url, database="running"):
    check, states = MILESTONES[milestone]
    if database not in states:
        raise ValueError("milestone %s has no check for this state of the database: %s" % (milestone, database))
    client = Client(url)
    try:
        return list(check(client, database))
    except Unreachable as error:
        return [str(error)]


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Check your Stockhouse from the outside.")
    parser.add_argument("milestone", choices=MILESTONES)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    state = parser.add_mutually_exclusive_group()
    state.add_argument("--database-stopped", dest="database", action="store_const", const="stopped",
                       help="expect a service that is alive and not ready")
    state.add_argument("--database-empty", dest="database", action="store_const", const="empty",
                       help="expect a service that waits for the migrations")
    parser.set_defaults(database="running")
    options = parser.parse_args(arguments)
    try:
        found = problems(options.milestone, options.url, options.database)
    except ValueError as error:
        parser.error(str(error))
    for problem in found:
        print("problem: " + problem)
    print("Milestone %s, database %s: %d problem(s)."
          % (options.milestone, options.database, len(found)))
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())
