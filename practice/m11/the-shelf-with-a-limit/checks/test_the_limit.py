"""The fixed tests of the challenge. They use the fixtures of Stockhouse."""
import pytest
from sqlalchemy import text

LAMP = {"sku": "LAMP-E27", "warehouse": "NORTH"}
LIMIT = 2_000_000_000


@pytest.fixture
def almost_full(session, shop):
    """North has room for 10 more lamps."""
    session.execute(text("UPDATE balances SET quantity = :units WHERE quantity = 25"), {"units": LIMIT - 10})
    session.commit()
    return shop


def lamps(shop):
    return [line["quantity"] for line in shop.get("/products/LAMP-E27/balances").json()["balances"]]


def lines(shop):
    return len(shop.get("/products/LAMP-E27/movements").json()["items"])


@pytest.mark.parametrize("reason", ["purchase", "correction"])
def test_more_than_the_limit_is_refused(almost_full, reason):
    answer = almost_full.post("/movements", json=LAMP | {"reason": reason, "quantity": 11})
    assert (answer.status_code, answer.json()["type"]) == (409, "/problems/too-many-units")


def test_the_refusal_says_the_limit(almost_full):
    answer = almost_full.post("/movements", json=LAMP | {"reason": "purchase", "quantity": 11})
    assert answer.json().get("limit") == LIMIT


def test_a_refused_purchase_changes_nothing(almost_full):
    before = lamps(almost_full), lines(almost_full)
    almost_full.post("/movements", json=LAMP | {"reason": "purchase", "quantity": 11})
    assert (lamps(almost_full), lines(almost_full)) == before


def test_a_transfer_to_a_full_warehouse_changes_neither_side(almost_full):
    almost_full.post("/movements", json=LAMP | {"warehouse": "SOUTH", "reason": "purchase", "quantity": 50})
    answer = almost_full.post("/transfers", json={"sku": "LAMP-E27", "origin": "SOUTH", "destination": "NORTH", "quantity": 11})
    assert (answer.status_code, lamps(almost_full)) == (409, [LIMIT - 10, 50])


def test_the_last_place_can_be_used(almost_full):
    answer = almost_full.post("/movements", json=LAMP | {"reason": "purchase", "quantity": 10})
    assert (answer.status_code, lamps(almost_full)[0]) == (201, LIMIT)


def test_a_full_warehouse_can_still_sell(almost_full):
    almost_full.post("/movements", json=LAMP | {"reason": "purchase", "quantity": 10})
    answer = almost_full.post("/movements", json=LAMP | {"reason": "sale", "quantity": 1})
    assert (answer.status_code, lamps(almost_full)[0]) == (201, LIMIT - 1)
