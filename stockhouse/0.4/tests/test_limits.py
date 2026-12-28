import pytest
from fastapi.testclient import TestClient

from app import stock
from app.limits import LARGEST
from app.main import create_app
from app.settings import Settings

SALE = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 1}


@pytest.mark.parametrize(("change", "field"), [
    ({"quantity": 10**12}, "quantity"), ({"quantity": 1.0}, "quantity"), ({"quantity": True}, "quantity"),
    ({"sku": "LAMP\x00"}, "sku"), ({"sku": "A" * 41}, "sku"), ({"warehouse": "north"}, "warehouse"), ({"discount": 5}, "discount")])
def test_what_comes_in_has_a_limit(shop, change, field):
    response = shop.post("/movements", json=SALE | change)
    assert (response.status_code, [one["field"] for one in response.json()["errors"]]) == (422, [field])


@pytest.mark.parametrize("path", [
    "/products/LAMP%00/balances", "/products/lamp/movements", "/products/LAMP-E27/movements?after=99999999999",
    "/products?after=%00", "/reservations/0", "/reservations/99999999999"])
def test_the_address_also_has_a_limit(shop, path):
    assert shop.get(path).status_code == 422


@pytest.mark.parametrize("key", ["", " ", "x" * 81, "two words"])
def test_a_key_that_is_not_a_key(shop, key):
    assert shop.post("/movements", json=SALE, headers={"Idempotency-Key": key}).status_code == 422


def test_a_large_body_is_refused_before_it_is_read(shop):
    response = shop.post("/movements", content=b"x" * (LARGEST + 1))
    assert (response.status_code, response.json()["type"]) == (413, "/problems/too-large")
    assert shop.post("/movements", content=iter([b"x"])).status_code == 411


def test_a_defect_of_the_service_says_nothing_about_itself(shop, engine, empty_url, monkeypatch):
    def broken(*arguments, **names):
        raise RuntimeError("SELECT password FROM users")

    monkeypatch.setattr(stock, "record_movement", broken)
    with TestClient(create_app(Settings(empty_url)), raise_server_exceptions=False, headers=shop.headers) as client:
        response = client.post("/movements", json=SALE)
    assert (response.status_code, response.json()["type"]) == (500, "/problems/internal")
    assert "password" not in response.text
