"""The suppliers, from the API to the table."""
import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

BRIGHT = {"code": "BRIGHT-CO", "name": "Bright and Company", "email": "orders@brightco.example"}


def refusal(response):
    return response.status_code, response.json()["type"].removeprefix("/problems/")


def test_a_manager_adds_a_supplier(shop):
    response = shop.post("/suppliers", json=BRIGHT)
    assert (response.status_code, response.json()) == (201, BRIGHT)
    assert shop.get("/suppliers/BRIGHT-CO").json() == BRIGHT


def test_a_seller_reads_and_does_not_add(shop, as_seller):
    assert refusal(shop.post("/suppliers", json=BRIGHT, headers=as_seller)) == (403, "not-allowed")
    shop.post("/suppliers", json=BRIGHT)
    assert shop.get("/suppliers/BRIGHT-CO", headers=as_seller).status_code == 200
    assert shop.get("/suppliers", headers=as_seller).json() == {"items": [BRIGHT], "next": None}


def test_a_repeated_code_is_refused_and_changes_nothing(shop):
    shop.post("/suppliers", json=BRIGHT)
    assert refusal(shop.post("/suppliers", json=BRIGHT | {"name": "Another"})) == (409, "already-exists")
    assert shop.get("/suppliers/BRIGHT-CO").json() == BRIGHT


@pytest.mark.parametrize(("change", "field"), [
    ({"code": "bright"}, "code"), ({"code": "A" * 21}, "code"), ({"name": ""}, "name"), ({"phone": "555"}, "phone"),
    ({"email": "orders"}, "email"), ({"email": "a@b@c"}, "email"), ({"email": "or ders@brightco.example"}, "email")])
def test_a_wrong_field_is_named(shop, change, field):
    response = shop.post("/suppliers", json=BRIGHT | change)
    assert refusal(response) == (422, "invalid-request")
    assert [one["field"] for one in response.json()["errors"]] == [field]


@pytest.mark.parametrize("limit", [1, 2, 3, 4])
def test_the_pages_give_each_supplier_once(shop, limit):
    for code in ("C-3", "A-1", "B-2"):
        shop.post("/suppliers", json=BRIGHT | {"code": code})
    seen, after = [], {}
    for _ in range(4):
        answer = shop.get("/suppliers", params={"limit": limit} | after).json()
        seen += [one["code"] for one in answer["items"]]
        if answer["next"] is None:
            break
        after = {"after": answer["next"]}
    assert answer["next"] is None and seen == ["A-1", "B-2", "C-3"]


def test_an_unknown_supplier(shop):
    assert refusal(shop.get("/suppliers/NOBODY")) == (404, "not-found")


def test_the_table_also_protects_the_code(session):
    with pytest.raises(IntegrityError, match="suppliers_code_format"):
        session.execute(text("INSERT INTO suppliers (code, name, email) VALUES ('bright co', 'x', 'a@b')"))
