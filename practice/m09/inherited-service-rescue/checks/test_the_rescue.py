"""The fixed tests of the project. They use the fixtures of Stockhouse."""
import dataclasses
import io
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy import event, text

from app import logs, stock
from app.database import build_engine
from app.main import create_app
from app.settings import DATABASE_URL, load_settings

ROOT = Path(__file__).resolve().parents[1]
LAMP = {"sku": "LAMP-E27", "warehouse": "NORTH"}
WAITING = text("""
WITH RECURSIVE waiting AS (
    SELECT pg_backend_pid() AS pid
    UNION
    SELECT l.pid FROM pg_locks AS l JOIN waiting AS w ON NOT l.granted AND w.pid = ANY(pg_blocking_pids(l.pid))
)
SELECT count(*) - 1 FROM waiting
""")


@pytest.fixture
def sale(shop):
    """10 of the 25 lamps were sold."""
    return shop.post("/movements", json=LAMP | {"reason": "sale", "quantity": 10}).json()["id"]


def give_back(shop, sale, quantity, **more):
    return shop.post("/returns", json={"sale": sale, "quantity": quantity, "reason": "unwanted"} | more)


def refusal(response):
    return response.status_code, response.json()["type"].removeprefix("/problems/")


def lamps(shop):
    return shop.get("/products/LAMP-E27/balances").json()["balances"][0]["quantity"]


def history(shop):
    return [(line["change"], line["reason"]) for line in shop.get("/products/LAMP-E27/movements").json()["items"]]


def returns(shop, **parameters):
    return shop.get("/returns", params=parameters).json()


def test_a_return_enters_the_balance_and_the_history(shop, as_seller, sale):
    response = shop.post("/returns", json={"sale": sale, "quantity": 2, "reason": "damaged", "note": "Broken glass"}, headers=as_seller)
    body = response.json()
    assert response.status_code == 201
    assert (body["recorded"], body["sale"], body["quantity"], body["balance"]) == (True, sale, 2, 17)
    assert lamps(shop) == 17 and history(shop)[0] == (2, "return")
    assert returns(shop)["items"] == [
        {"id": body["id"], "sale": sale, "sku": "LAMP-E27", "quantity": 2, "reason": "damaged", "note": "Broken glass"}]


def test_all_the_returns_of_a_sale_never_pass_what_was_sold(shop, sale):
    assert [give_back(shop, sale, quantity).status_code for quantity in (6, 3)] == [201, 201]
    response = give_back(shop, sale, 2)
    assert refusal(response) == (409, "not-enough-units") and response.json()["available"] == 1
    assert give_back(shop, sale, 1).status_code == 201 and lamps(shop) == 25


@pytest.mark.parametrize(("movement", "expected"), [(999, (404, "not-found")), (1, (422, "invalid-request")), (3, (422, "invalid-request"))])
def test_only_a_sale_that_exists_can_be_returned(shop, movement, expected):
    """In the sample data, 1 is a purchase and 3 is a correction that took units away."""
    assert refusal(give_back(shop, movement, 1)) == expected
    assert lamps(shop) == 25 and returns(shop)["items"] == []


@pytest.mark.parametrize("quantity", [0, -1])
def test_a_return_of_nothing_is_refused(shop, sale, quantity):
    assert refusal(give_back(shop, sale, quantity)) == (422, "invalid-request") and lamps(shop) == 15


def test_two_returns_of_the_same_sale_at_once_are_one(shop, engine, sale):
    """The test holds the balance until both requests are in the middle of their work."""
    with ThreadPoolExecutor(2) as pool, engine.connect() as first:
        first.execute(text("SELECT quantity FROM balances WHERE quantity = 15 FOR UPDATE"))
        both = [pool.submit(give_back, shop, sale, 10) for _ in range(2)]
        limit = time.monotonic() + 5
        while first.scalar(WAITING) < 2 and not any(one.done() for one in both) and time.monotonic() < limit:
            time.sleep(0.01)
        first.rollback()
        codes = sorted(one.result(timeout=10).status_code for one in both)
    assert (codes, lamps(shop)) == ([201, 409], 25)


def test_a_return_that_fails_halfway_leaves_nothing_and_says_so(shop, session, sale):
    """The balance is near the limit of its column, so the units cannot enter."""
    session.execute(text("UPDATE balances SET quantity = 2147483647 WHERE quantity = 15"))
    session.commit()
    assert give_back(shop, sale, 5).status_code >= 400
    assert returns(shop)["items"] == [] and history(shop)[0] == (-10, "sale")


def test_a_seller_does_not_see_the_people(shop, as_seller):
    assert refusal(shop.get("/people", headers=as_seller)) == (403, "not-allowed")


def test_the_list_of_people_has_three_fields_and_no_hash(shop):
    response = shop.get("/people")
    assert "$" not in response.text
    assert response.json() == {"items": [{"username": "ana", "role": "seller", "active": True},
                                         {"username": "marina", "role": "manager", "active": True}]}


def test_the_list_of_returns_has_pages(shop, sale):
    numbers = [give_back(shop, sale, 1).json()["id"] for _ in range(5)]
    seen, after = [], {}
    for _ in range(4):
        answer = returns(shop, limit=2, **after)
        assert len(answer["items"]) <= 2
        seen += [one["id"] for one in answer["items"]]
        if answer.get("next") is None:
            break
        after = {"after": answer["next"]}
    assert seen == numbers[::-1]
    assert shop.get("/returns", params={"limit": 101}).status_code == 422


def test_a_longer_list_of_returns_does_not_need_more_queries(shop, sale):
    seen = []
    event.listen(shop.app.state.engine, "before_cursor_execute", lambda *arguments: seen.append(1))
    counts = []
    for number in (1, 6):
        for _ in range(number):
            assert give_back(shop, sale, 1).status_code == 201
        seen.clear()
        returns(shop)
        counts.append(len(seen))
    assert counts[0] == counts[1]


@pytest.mark.parametrize(("name", "found"), [("LAMP", ["LAMP-E27"]), ("O'Neill", ["DESK-1"]), ("50%", ["DESK-2"]), ("_", [])])
def test_the_search_takes_the_text_as_it_is(shop, name, found):
    shop.post("/products", json={"sku": "DESK-1", "name": "O'Neill desk light"})
    shop.post("/products", json={"sku": "DESK-2", "name": "Desk light, 50% power"})
    response = shop.get("/products/search", params={"name": name})
    assert (response.status_code, [one["sku"] for one in response.json()["items"]]) == (200, found)


@pytest.mark.parametrize("more", [{}, {"STOCKHOUSE_DEBUG": "1"}])
def test_in_the_shop_an_error_says_nothing_about_the_inside(shop, url, monkeypatch, more):
    def broken(*arguments, **names):
        raise RuntimeError("the inside of the service")

    monkeypatch.setattr(stock, "record_movement", broken)
    settings = load_settings({DATABASE_URL: "postgresql+psycopg://ana:secret@localhost/stock"} | more)
    with TestClient(create_app(dataclasses.replace(settings, database_url=url)), headers=shop.headers) as client:
        response = client.post("/movements", json=LAMP | {"reason": "sale", "quantity": 1})
    assert refusal(response) == (500, "internal") and "inside" not in response.text


def test_the_note_of_a_customer_never_reaches_the_log(shop, sale):
    output = io.StringIO()
    handler = logging.StreamHandler(output)
    handler.setFormatter(logs.JsonLine())
    logs.logger.addHandler(handler)
    try:
        assert give_back(shop, sale, 1, note="Carla, blue door").status_code == 201
    finally:
        logs.logger.removeHandler(handler)
    lines = [json.loads(line) for line in output.getvalue().splitlines()]
    assert any(line["event"] == "request" for line in lines) and "blue door" not in output.getvalue()


def test_the_migrations_work_in_a_shop_that_already_has_returns(alembic, empty_url):
    engine = build_engine(empty_url)
    try:
        command.upgrade(alembic, "0005")
        with engine.begin() as connection:
            for statement in ("INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'LED lamp E27')",
                              "INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North')",
                              "INSERT INTO users (username, password, role) VALUES ('ana', 'x', 'seller')",
                              "INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -5, 'sale')",
                              "INSERT INTO returns (movement_id, quantity, note, user_id) VALUES (1, 2, 'Old', 1)"):
                connection.execute(text(statement))
        command.upgrade(alembic, "head")
        command.check(alembic)
        with engine.connect() as connection:
            assert [tuple(row) for row in connection.execute(text("SELECT quantity, note, reason FROM returns"))] == [(2, "Old", "not-recorded")]
    finally:
        engine.dispose()


def test_the_plan_is_written():
    assert "TODO" not in (ROOT / "RESCUE.md").read_text(encoding="utf-8")
