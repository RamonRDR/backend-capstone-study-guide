"""The fixed tests of the project. They use the fixtures of Stockhouse."""
import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from alembic import command
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.database import build_engine
from tests.test_simultaneous import wait_for_someone_blocked
from tools.contract import PROMISED, breaking_changes, current

BRIGHT = {"code": "BRIGHT-CO", "name": "Bright and Company", "email": "orders@brightco.example"}


def refusal(response):
    return response.status_code, response.json()["type"].removeprefix("/problems/")


def add(shop, code="BRIGHT-CO", **changes):
    return shop.post("/suppliers", json=BRIGHT | {"code": code} | changes)


def test_a_new_supplier_can_be_read(shop):
    response = add(shop)
    assert (response.status_code, response.json()) == (201, BRIGHT)
    response = shop.get("/suppliers/BRIGHT-CO")
    assert (response.status_code, response.json()) == (200, BRIGHT)


def test_an_unknown_supplier_is_not_found(shop):
    assert refusal(shop.get("/suppliers/NOBODY")) == (404, "not-found")


def test_only_a_manager_adds_and_everyone_reads(shop, as_seller):
    assert refusal(shop.post("/suppliers", json=BRIGHT, headers=as_seller)) == (403, "not-allowed")
    assert add(shop).status_code == 201
    for path in ("/suppliers", "/suppliers/BRIGHT-CO"):
        assert shop.get(path, headers=as_seller).status_code == 200
        assert refusal(shop.get(path, headers={"Authorization": "Bearer wrong"})) == (401, "not-authenticated")


def test_a_repeated_code_is_refused_and_changes_nothing(shop):
    add(shop)
    assert refusal(add(shop, name="Another", email="another@brightco.example")) == (409, "already-exists")
    assert shop.get("/suppliers/BRIGHT-CO").json() == BRIGHT


def test_a_repeated_code_is_refused_also_when_both_arrive_together(shop, engine):
    """The test plays the first request, and does not finish before the second one waits for it."""
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text("INSERT INTO suppliers (code, name, email) VALUES ('BRIGHT-CO', 'First', 'a@b.example')"))
        second = pool.submit(add, shop)
        try:
            wait_for_someone_blocked(first)
        finally:
            first.commit()
        assert refusal(second.result(timeout=10)) == (409, "already-exists")


def test_two_suppliers_may_share_an_email(shop):
    assert [add(shop, code).status_code for code in ("BRIGHT-CO", "BRIGHT-SOUTH")] == [201, 201]


@pytest.mark.parametrize(("change", "field"), [
    ({"code": "bright"}, "code"), ({"code": "A" * 21}, "code"), ({"name": ""}, "name"), ({"name": "x" * 201}, "name"),
    ({"email": "orders"}, "email"), ({"email": "@brightco.example"}, "email"), ({"email": "orders@"}, "email"),
    ({"email": "or ders@brightco.example"}, "email"), ({"email": "a@b@brightco.example"}, "email"),
    ({"email": "a" * 254 + "@b"}, "email"), ({"email": None}, "email"), ({"phone": "555"}, "phone")])
def test_a_wrong_field_is_named(shop, change, field):
    response = shop.post("/suppliers", json=BRIGHT | change)
    assert refusal(response) == (422, "invalid-request")
    assert [one["field"] for one in response.json()["errors"]] == [field]


@pytest.mark.parametrize("limit", [1, 2, 3, 4])
def test_the_pages_give_each_supplier_once_in_the_order_of_the_codes(shop, limit):
    for code in ("C-3", "A-1", "B-2"):
        add(shop, code)
    seen, after = [], {}
    for _ in range(5):
        answer = shop.get("/suppliers", params={"limit": limit} | after).json()
        assert set(answer) == {"items", "next"} and len(answer["items"]) <= limit
        seen += [one["code"] for one in answer["items"]]
        if answer["next"] is None:
            break
        after = {"after": answer["next"]}
    assert answer["next"] is None and seen == ["A-1", "B-2", "C-3"]


@pytest.mark.parametrize("limit", [0, 101])
def test_a_page_has_a_limit(shop, limit):
    assert refusal(shop.get("/suppliers", params={"limit": limit})) == (422, "invalid-request")


@pytest.mark.parametrize("statement", [
    "INSERT INTO suppliers (code, name, email) VALUES ('BRIGHT-CO', 'Again', 'a@b.example')",
    "INSERT INTO suppliers (code, name, email) VALUES ('bright co', 'Wrong code', 'a@b.example')",
    "INSERT INTO suppliers (code, name) VALUES ('BRIGHT-2', 'No e-mail')"])
def test_the_table_refuses_what_the_api_would_refuse(shop, session, statement):
    assert add(shop).status_code == 201
    with pytest.raises(IntegrityError):
        session.execute(text(statement))


def test_the_migration_goes_down_and_up_and_agrees_with_the_models(alembic, empty_url):
    engine = build_engine(empty_url)
    try:
        command.upgrade(alembic, "head")
        command.check(alembic)
        assert "suppliers" in inspect(engine).get_table_names()
        command.downgrade(alembic, "0004")
        assert "suppliers" not in inspect(engine).get_table_names()
        command.upgrade(alembic, "head")
    finally:
        engine.dispose()


def test_what_was_promised_before_still_works():
    assert breaking_changes(json.loads(PROMISED.read_text(encoding="utf-8")), current()) == []
