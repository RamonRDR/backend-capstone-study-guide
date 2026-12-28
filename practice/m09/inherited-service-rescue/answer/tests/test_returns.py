"""Returns and search: what must never happen again, one test for each defect that was found."""
import io
import logging
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import event, text

from app import logs
from tests.test_simultaneous import wait_for_someone_blocked
from tests.test_stock import history, refusal, units


@pytest.fixture
def sale(shop):
    """10 of the 25 lamps were sold."""
    return shop.post("/movements", json={"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 10}).json()["id"]


def give_back(shop, sale, quantity, **more):
    return shop.post("/returns", json={"sale": sale, "quantity": quantity, "reason": "unwanted"} | more)


def test_a_return_brings_the_units_back_with_a_line_in_the_history(shop, sale):
    response = give_back(shop, sale, 2)
    assert (response.status_code, response.json()["balance"]) == (201, 17)
    assert units(shop)[0] == (17, 17) and history(shop)[0] == ("NORTH", 2, "return")


def test_the_returns_of_a_sale_never_add_up_to_more_than_it(shop, sale):
    assert give_back(shop, sale, 6).status_code == 201
    response = give_back(shop, sale, 5)
    assert refusal(response) == (409, "not-enough-units") and response.json()["available"] == 4
    assert units(shop)[0] == (21, 21)


@pytest.mark.parametrize(("movement", "quantity", "expected"), [
    (999, 1, (404, "not-found")), (1, 1, (422, "invalid-request")), (2, 0, (422, "invalid-request")), (2, -1, (422, "invalid-request"))])
def test_what_cannot_be_returned_is_refused(shop, movement, quantity, expected):
    """In the sample data, 1 is a purchase and 2 is a sale."""
    assert refusal(give_back(shop, movement, quantity)) == expected and units(shop)[0] == (25, 25)


def test_two_returns_of_the_same_sale_wait_for_each_other(shop, engine, sale):
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text("SELECT id FROM movements WHERE id = :id FOR UPDATE"), {"id": sale})
        second = pool.submit(give_back, shop, sale, 10)
        try:
            wait_for_someone_blocked(first)
            first.execute(text("INSERT INTO returns (movement_id, quantity, reason, user_id) VALUES (:id, 1, 'damaged', 1)"), {"id": sale})
        finally:
            first.commit()
        assert refusal(second.result(timeout=10)) == (409, "not-enough-units")


def test_the_number_of_queries_does_not_grow_with_the_list(shop, sale):
    def queries():
        seen = []
        event.listen(shop.app.state.engine, "before_cursor_execute", lambda *arguments: seen.append(arguments[2]))
        assert shop.get("/returns").status_code == 200
        return len(seen)

    give_back(shop, sale, 1)
    first = queries()
    for _ in range(5):
        give_back(shop, sale, 1)
    assert queries() == first


def test_the_note_never_reaches_the_log(shop, sale):
    output = io.StringIO()
    handler = logging.StreamHandler(output)
    handler.setFormatter(logs.JsonLine())
    logs.logger.addHandler(handler)
    try:
        assert give_back(shop, sale, 1, note="Carla, blue door").status_code == 201
    finally:
        logs.logger.removeHandler(handler)
    assert "request" in output.getvalue() and "Carla" not in output.getvalue()


@pytest.mark.parametrize(("name", "found"), [("lamp", ["LAMP-E27"]), ("Neill's", ["LAMP-ON"]), ("50%", ["LAMP-50"]), ("%", ["LAMP-50"])])
def test_the_search_takes_the_text_as_it_is(shop, name, found):
    shop.post("/products", json={"sku": "LAMP-ON", "name": "O'Neill's desk light"})
    shop.post("/products", json={"sku": "LAMP-50", "name": "Light, 50% power"})
    assert [one["sku"] for one in shop.get("/products/search", params={"name": name}).json()["items"]] == found
