"""The fixed tests of the project. They use the fixtures of Stockhouse."""
import json
from pathlib import Path

import pytest
from alembic import command
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.database import build_engine
from tools.contract import PROMISED, breaking_changes, current

PRODUCTS = {
    # product: units in North, units in South, set aside and still open, set aside and released, minimum
    "PLUG-3": (4, 3, [2], [], 10),
    "FUSE-16": (0, 0, [], [], 6),
    "TAPE-5": (8, 0, [2, 1], [3], 5),
    "BULB-9": (10, 0, [4], [], 0),
    "CLAMP-2": (5, 5, [1, 2], [], 8),
}
BY_HAND = [("CLAMP-2", 7, 8, 1), ("FUSE-16", 0, 6, 6), ("PLUG-3", 5, 10, 5)]


@pytest.fixture
def shelves(shop):
    for sku, (north, south, kept, released, minimum) in PRODUCTS.items():
        assert shop.post("/products", json={"sku": sku, "name": "Product " + sku}).status_code == 201
        for warehouse, units in (("NORTH", north), ("SOUTH", south)):
            if units:
                shop.post("/movements", json={"sku": sku, "warehouse": warehouse, "reason": "purchase", "quantity": units})
        for units in kept + released:
            body = {"sku": sku, "warehouse": "NORTH", "quantity": units, "reference": "ORDER-7"}
            number = shop.post("/reservations", json=body).json()["id"]
            if units in released:
                shop.post(f"/reservations/{number}/release")
        assert shop.put(f"/products/{sku}/minimum", json={"minimum": minimum}).status_code == 200
    return shop


def refusal(response):
    return response.status_code, response.json()["type"].removeprefix("/problems/")


def lines(answer):
    return [(one["sku"], one["available"], one["minimum"], one["missing"]) for one in answer["items"]]


def report(shop):
    return lines(shop.get("/reports/low-stock").json())


def test_the_report_agrees_with_the_table_of_the_statement(shelves):
    response = shelves.get("/reports/low-stock")
    assert (response.status_code, response.json()["next"], lines(response.json())) == (200, None, BY_HAND)
    assert response.json()["items"][0]["name"] == "Product CLAMP-2"


def test_the_query_agrees_with_the_table_of_the_statement(shelves, session):
    query = (Path(__file__).resolve().parents[1] / "queries/what-to-buy.sql").read_text(encoding="utf-8")
    session.rollback()
    rows = session.execute(text(query))
    assert list(rows.keys()) == ["sku", "available", "minimum", "missing"]
    assert [tuple(row) for row in rows] == BY_HAND


def test_a_product_leaves_the_report_when_it_reaches_the_minimum(shelves):
    purchase = {"sku": "PLUG-3", "warehouse": "SOUTH", "reason": "purchase", "quantity": 4}
    shelves.post("/movements", json=purchase)
    assert ("PLUG-3", 9, 10, 1) in report(shelves)
    shelves.post("/movements", json=purchase | {"quantity": 1})
    assert [one[0] for one in report(shelves)] == ["CLAMP-2", "FUSE-16"]


def test_a_new_product_has_no_minimum_and_never_appears(shop):
    shop.post("/products", json={"sku": "NEW-1", "name": "New"})
    assert report(shop) == []


@pytest.mark.parametrize("limit", [1, 2, 3])
def test_the_pages_give_each_line_once(shelves, limit):
    seen, after = [], {}
    for _ in range(4):
        answer = shelves.get("/reports/low-stock", params={"limit": limit} | after).json()
        seen += lines(answer)
        if answer["next"] is None:
            break
        after = {"after": answer["next"]}
    assert answer["next"] is None and seen == BY_HAND


def test_the_answer_repeats_the_new_minimum(shop):
    response = shop.put("/products/LAMP-E27/minimum", json={"minimum": 30})
    assert (response.status_code, response.json()) == (200, {"sku": "LAMP-E27", "minimum": 30})
    assert report(shop) == [("LAMP-E27", 25, 30, 5)]
    assert shop.put("/products/LAMP-E27/minimum", json={"minimum": 0}).status_code == 200 and report(shop) == []


def test_only_a_manager_changes_the_minimum_and_everyone_reads(shop, as_seller):
    path = "/products/LAMP-E27/minimum"
    assert refusal(shop.put(path, json={"minimum": 30}, headers=as_seller)) == (403, "not-allowed")
    assert shop.get("/reports/low-stock", headers=as_seller).json()["items"] == []


@pytest.mark.parametrize("body", [{"minimum": -1}, {"minimum": 1_000_001}, {"minimum": "5"}, {"minimum": None}, {}])
def test_a_minimum_that_makes_no_sense_is_refused(shop, body):
    assert refusal(shop.put("/products/LAMP-E27/minimum", json=body)) == (422, "invalid-request")


def test_an_unknown_product_is_not_found(shop):
    assert refusal(shop.put("/products/NOTHING/minimum", json={"minimum": 5})) == (404, "not-found")


def test_the_list_of_products_did_not_change(shelves):
    items = shelves.get("/products").json()["items"]
    assert {one["sku"]: (one["quantity"], one["available"]) for one in items} == {
        "BULB-9": (10, 6), "CABLE-10": (65, 65), "CLAMP-2": (10, 7), "FUSE-16": (0, 0), "LAMP-E27": (25, 25),
        "PLUG-3": (7, 5), "SWITCH-1": (0, 0), "TAPE-5": (8, 5)}


def test_the_table_refuses_a_negative_minimum(session):
    session.execute(text("UPDATE products SET minimum = 3 WHERE sku = 'LAMP-E27'"))
    with pytest.raises(IntegrityError):
        session.execute(text("UPDATE products SET minimum = -1 WHERE sku = 'LAMP-E27'"))


def test_old_products_and_the_previous_version_get_a_minimum_of_zero(alembic, empty_url):
    engine = build_engine(empty_url)
    try:
        command.upgrade(alembic, "0004")
        with engine.begin() as connection:
            connection.execute(text("INSERT INTO products (sku, name) VALUES ('OLD-1', 'Before the migration')"))
        command.upgrade(alembic, "head")
        command.check(alembic)
        with engine.begin() as connection:
            connection.execute(text("INSERT INTO products (sku, name) VALUES ('OLD-2', 'Version 1.0 still runs')"))
            assert connection.execute(text("SELECT minimum FROM products")).scalars().all() == [0, 0]
        command.downgrade(alembic, "0004")
        assert "minimum" not in [column["name"] for column in inspect(engine).get_columns("products")]
    finally:
        engine.dispose()


def test_what_was_promised_before_still_works():
    assert breaking_changes(json.loads(PROMISED.read_text(encoding="utf-8")), current()) == []
