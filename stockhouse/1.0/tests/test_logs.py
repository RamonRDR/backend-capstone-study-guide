"""Each request leaves one line that can be found, and no line says too much."""
import io
import json
import logging
import re

import pytest
from fastapi.testclient import TestClient

from app import logs, stock
from app.main import create_app
from app.settings import Settings

SALE = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 1}


@pytest.fixture
def lines():
    """Call it to read what was written since the last time."""
    output = io.StringIO()
    handler = logging.StreamHandler(output)
    handler.setFormatter(logs.JsonLine())
    logs.logger.addHandler(handler)

    def read():
        text = output.getvalue()
        output.seek(0)
        output.truncate()
        return [json.loads(line) for line in text.splitlines()]

    yield read
    logs.logger.removeHandler(handler)


def test_a_request_can_be_found_by_its_number(shop, lines):
    response = shop.get("/products/LAMP-E27/balances")
    line, = lines()
    assert re.fullmatch("[0-9a-f]{16}", response.headers["X-Request-ID"])
    assert line["request"] == response.headers["X-Request-ID"]
    assert (line["method"], line["route"], line["status"], line["user"]) == ("GET", "/products/{sku}/balances", 200, 1)
    assert line["ms"] >= 0 and line["time"].endswith("+00:00")


def test_the_number_is_ours_and_never_repeats(client):
    chosen = {"X-Request-ID": "chosen"}
    numbers = {client.get("/health", headers=chosen).headers["X-Request-ID"] for _ in range(3)}
    assert len(numbers) == 3 and "chosen" not in numbers


@pytest.mark.parametrize(("method", "path", "arguments", "status"), [
    ("GET", "/no-such-address", {}, 404),
    ("GET", "/products", {"headers": {"Authorization": "Bearer wrong"}}, 401),
    ("POST", "/movements", {"content": b"x" * 20000}, 413),
    ("POST", "/movements", {"json": SALE | {"quantity": 500}}, 409)])
def test_a_refusal_also_has_a_line_and_a_number(shop, lines, method, path, arguments, status):
    response = shop.request(method, path, **arguments)
    line, = lines()
    assert (response.status_code, line["status"], line["request"]) == (status, status, response.headers["X-Request-ID"])


def test_no_line_says_too_much(shop, lines):
    shop.post("/login", json={"username": "ana", "password": "practice-only"})
    shop.get("/products?token=my-secret-token")
    shop.get("/my-secret-token")
    shop.post("/reservations", json={"sku": "LAMP-E27", "warehouse": "NORTH", "quantity": 1, "reference": "ORDER-7"})
    written = json.dumps(lines())
    for hidden in ("practice-only", "my-secret-token", "ana", "marina", "ORDER-7", "Bearer"):
        assert hidden not in written


def test_a_defect_is_found_with_the_number_that_the_client_received(shop, url, monkeypatch, lines):
    def broken(*arguments, **names):
        raise RuntimeError("the name of a customer")

    monkeypatch.setattr(stock, "record_movement", broken)
    with TestClient(create_app(Settings(url)), headers=shop.headers) as client:
        lines()
        response = client.post("/movements", json=SALE)
    defect, request = lines()[:2]
    assert response.status_code == 500 and response.json()["request"] == defect["request"] == request["request"]
    assert (defect["event"], defect["level"], defect["error"]) == ("defect", "error", "RuntimeError")
    assert re.fullmatch(r"routes\.py:\d+", defect["where"]) and "customer" not in json.dumps(defect)


def test_the_reason_of_an_unavailable_database_is_in_the_log(client_without_database, lines):
    response = client_without_database.get("/products", headers={"Authorization": "Bearer any"})
    reason, request = lines()
    assert response.status_code == request["status"] == 503 and request["level"] == "error"
    assert reason["event"] == "database unavailable" and "port 1 failed" in reason["reason"]
    assert "nothing" not in reason["reason"]  # the password


def test_only_the_failures_of_the_health_checks_are_news(client, client_without_database, lines):
    lines()
    assert (client.get("/health").status_code, client.get("/ready").status_code, lines()) == (200, 200, [])
    client_without_database.get("/ready")
    assert [line["route"] for line in lines()] == ["/ready"]
