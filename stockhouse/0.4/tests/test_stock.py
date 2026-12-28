"""The examples of docs/acceptance.md, through the API and with a real PostgreSQL."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from sqlalchemy import text

DISAGREEMENTS = (Path(__file__).resolve().parents[1] / "queries/disagreements.sql").read_text(encoding="utf-8")


def units(shop, sku="LAMP-E27"):
    """The quantity and the available units in North and in South."""
    return [(line["quantity"], line["available"]) for line in shop.get(f"/products/{sku}/balances").json()["balances"]]


def history(shop, sku="LAMP-E27"):
    return [(line["warehouse"], line["change"], line["reason"]) for line in shop.get(f"/products/{sku}/movements").json()["items"]]


def sell(shop, quantity, **headers):
    body = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": quantity}
    return shop.post("/movements", json=body, headers=headers)


def move(shop, quantity, origin="NORTH", destination="SOUTH"):
    return shop.post("/transfers", json={"sku": "LAMP-E27", "origin": origin, "destination": destination, "quantity": quantity})


def set_aside(shop, quantity):
    return shop.post("/reservations", json={"sku": "LAMP-E27", "warehouse": "NORTH", "quantity": quantity, "reference": "ORDER-7"})


def refusal(response):
    assert response.headers["content-type"] == "application/problem+json"
    body = response.json()
    assert body["status"] == response.status_code
    return response.status_code, body["type"].removeprefix("/problems/")


@pytest.fixture(autouse=True)
def the_history_explains_every_balance(session):
    """After each test of this file, whatever it did."""
    yield
    session.rollback()
    assert session.execute(text(DISAGREEMENTS)).all() == []


def test_a_sale_leaves_one_line_in_the_history(shop):
    response = sell(shop, 10)
    assert (response.status_code, response.json()["balance"]) == (201, 15)
    assert units(shop) == [(15, 15), (0, 0)]
    assert history(shop)[0] == ("NORTH", -10, "sale") and len(history(shop)) == 6


def test_the_last_unit_can_be_sold(shop):
    assert sell(shop, 25).json()["balance"] == 0


def test_a_refused_sale_changes_nothing(shop):
    response = sell(shop, 26)
    assert refusal(response) == (409, "not-enough-units") and response.json()["available"] == 25
    assert units(shop) == [(25, 25), (0, 0)] and len(history(shop)) == 5


@pytest.mark.parametrize("quantity", [0, -5, "ten", "10", 1_000_001, 10**30, None])
def test_a_quantity_that_makes_no_sense(shop, quantity):
    response = sell(shop, quantity)
    assert refusal(response) == (422, "invalid-request")
    assert response.json()["errors"][0]["field"] == "quantity"


@pytest.mark.parametrize(("sku", "warehouse"), [("LAMP-E99", "NORTH"), ("LAMP-E27", "EAST")])
def test_an_unknown_code(shop, sku, warehouse):
    body = {"sku": sku, "warehouse": warehouse, "reason": "sale", "quantity": 1}
    assert refusal(shop.post("/movements", json=body)) == (404, "not-found")


def test_a_purchase_and_a_correction(shop):
    body = {"sku": "SWITCH-1", "warehouse": "SOUTH", "reason": "purchase", "quantity": 8}
    assert shop.post("/movements", json=body).json()["balance"] == 8
    assert shop.post("/movements", json=body | {"reason": "correction", "quantity": -1}).json()["balance"] == 7
    assert history(shop, "SWITCH-1") == [("SOUTH", -1, "correction"), ("SOUTH", 8, "purchase")]


def test_a_client_cannot_record_half_a_transfer(shop):
    body = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "transfer", "quantity": 1}
    assert refusal(shop.post("/movements", json=body)) == (422, "invalid-request")


def test_a_transfer_changes_both_sides(shop):
    response = move(shop, 10)
    assert response.status_code == 201
    assert (response.json()["origin_balance"], response.json()["destination_balance"]) == (15, 10)
    assert units(shop) == [(15, 15), (10, 10)]
    assert sorted(history(shop)[:2]) == [("NORTH", -10, "transfer"), ("SOUTH", 10, "transfer")]


@pytest.mark.parametrize(("quantity", "origin", "destination", "expected"), [
    (26, "NORTH", "SOUTH", (409, "not-enough-units")), (1, "SOUTH", "NORTH", (409, "not-enough-units")),
    (10, "NORTH", "EAST", (404, "not-found")), (10, "NORTH", "NORTH", (422, "invalid-request")),
    (0, "NORTH", "SOUTH", (422, "invalid-request"))])
def test_a_refused_transfer_changes_neither_side(shop, quantity, origin, destination, expected):
    assert refusal(move(shop, quantity, origin, destination)) == expected
    assert units(shop) == [(25, 25), (0, 0)] and len(history(shop)) == 5


def test_units_set_aside_stay_in_the_balance_and_are_not_available(shop):
    assert set_aside(shop, 20).json()["state"] == "open"
    assert units(shop)[0] == (25, 5)
    for response in (sell(shop, 10), move(shop, 10), set_aside(shop, 10)):
        assert refusal(response) == (409, "not-enough-units") and response.json()["available"] == 5
    assert sell(shop, 5).status_code == 201


def test_a_released_reservation_gives_the_units_back(shop):
    number = set_aside(shop, 20).json()["id"]
    assert shop.post(f"/reservations/{number}/release").json()["state"] == "released"
    assert units(shop)[0] == (25, 25) and len(history(shop)) == 5


def test_a_delivered_reservation_becomes_a_sale(shop):
    number = set_aside(shop, 25).json()["id"]
    assert shop.post(f"/reservations/{number}/deliver").json()["state"] == "delivered"
    assert units(shop)[0] == (0, 0) and history(shop)[0] == ("NORTH", -25, "sale")
    assert shop.get(f"/reservations/{number}").json()["state"] == "delivered"


@pytest.mark.parametrize("first", ["release", "deliver"])
@pytest.mark.parametrize("second", ["release", "deliver"])
def test_a_reservation_closes_once(shop, first, second):
    number = set_aside(shop, 20).json()["id"]
    closed = shop.post(f"/reservations/{number}/{first}").json()["state"]
    before = units(shop)
    response = shop.post(f"/reservations/{number}/{second}")
    assert refusal(response) == (409, "reservation-closed") and response.json()["state"] == closed
    assert units(shop) == before


def test_a_reservation_that_does_not_exist(shop):
    assert refusal(shop.post("/reservations/99/release")) == (404, "not-found")


def test_a_repeated_request_changes_the_stock_once(shop):
    first, second = (sell(shop, 10, **{"Idempotency-Key": "till-1-0042"}) for _ in range(2))
    assert first.status_code == second.status_code == 201 and first.json() == second.json()
    assert units(shop)[0] == (15, 15) and len(history(shop)) == 6


def test_a_key_belongs_to_one_request(shop):
    assert sell(shop, 10, **{"Idempotency-Key": "till-1-0042"}).status_code == 201
    assert refusal(sell(shop, 9, **{"Idempotency-Key": "till-1-0042"})) == (422, "key-reused")


def test_a_refused_request_does_not_use_its_key(shop):
    key = {"Idempotency-Key": "till-1-0043"}
    assert sell(shop, 26, **key).status_code == 409
    shop.post("/movements", json={"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "purchase", "quantity": 1})
    assert sell(shop, 26, **key).status_code == 201


def together(count, work):
    with ThreadPoolExecutor(count) as pool:
        return list(pool.map(work, range(count)))


def test_twenty_sellers_and_five_units(shop):
    sell(shop, 20)
    codes = together(20, lambda _: sell(shop, 1).status_code)
    assert (codes.count(201), codes.count(409)) == (5, 15)
    assert units(shop)[0] == (0, 0)


def test_the_same_key_twenty_times_at_once(shop):
    answers = together(20, lambda _: sell(shop, 1, **{"Idempotency-Key": "till-1-0044"}).json()["id"])
    assert len(set(answers)) == 1 and units(shop)[0] == (24, 24)


def test_opposite_transfers_do_not_block_each_other(shop):
    assert move(shop, 12).status_code == 201
    codes = together(20, lambda number: move(shop, 1, *(("NORTH", "SOUTH") if number % 2 else ("SOUTH", "NORTH"))).status_code)
    assert codes == [201] * 20 and units(shop) == [(13, 13), (12, 12)]


def test_a_reservation_is_delivered_once_by_twenty_requests(shop):
    number = set_aside(shop, 20).json()["id"]
    codes = together(20, lambda _: shop.post(f"/reservations/{number}/deliver").status_code)
    assert (codes.count(200), codes.count(409)) == (1, 19) and units(shop)[0] == (5, 5)


def test_without_the_database_the_refusal_has_the_same_format(client_without_database):
    response = client_without_database.get("/products", headers={"Authorization": "Bearer any"})
    assert refusal(response) == (503, "unavailable")
