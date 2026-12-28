"""What to buy, compared with the table that was filled in by hand."""
from pathlib import Path

import pytest
from sqlalchemy import text

QUERY = (Path(__file__).resolve().parents[1] / "queries/what-to-buy.sql").read_text(encoding="utf-8")
PRODUCTS = {
    # product: units in North, units in South, set aside and still open, set aside and released, minimum
    "PLUG-3": (4, 3, [2], [], 10),
    "FUSE-16": (0, 0, [], [], 6),
    "TAPE-5": (8, 0, [2, 1], [3], 5),
    "BULB-9": (10, 0, [4], [], 0),
    "CLAMP-2": (5, 5, [1, 2], [], 8),
}
# product, available, minimum, missing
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


def report(shop, **parameters):
    items = shop.get("/reports/low-stock", params=parameters).json()["items"]
    return [(one["sku"], one["available"], one["minimum"], one["missing"]) for one in items]


def test_the_report_agrees_with_the_table_by_hand(shelves):
    assert report(shelves) == BY_HAND


def test_the_query_agrees_with_the_table_by_hand(shelves, session):
    session.rollback()
    assert [tuple(row) for row in session.execute(text(QUERY))] == BY_HAND


def test_buying_what_is_missing_empties_the_report(shelves):
    for sku, _, _, missing in BY_HAND:
        body = {"sku": sku, "warehouse": "SOUTH", "reason": "purchase", "quantity": missing}
        assert shelves.post("/movements", json=body).status_code == 201
    assert report(shelves) == []


def test_only_a_manager_changes_the_minimum(shelves, as_seller):
    response = shelves.put("/products/PLUG-3/minimum", json={"minimum": 0}, headers=as_seller)
    assert response.status_code == 403 and report(shelves) == BY_HAND


@pytest.mark.parametrize(("path", "minimum", "status"), [
    ("/products/PLUG-3/minimum", -1, 422), ("/products/PLUG-3/minimum", "5", 422), ("/products/NOTHING/minimum", 5, 404)])
def test_a_minimum_that_makes_no_sense(shelves, path, minimum, status):
    assert shelves.put(path, json={"minimum": minimum}).status_code == status
