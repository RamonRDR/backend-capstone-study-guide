"""The promise in contract.json against the code of today. No database is needed."""
import copy
import json

import pytest

from tools.contract import PROMISED, breaking_changes, current


@pytest.fixture(scope="module")
def promised():
    return json.loads(PROMISED.read_text(encoding="utf-8"))


def test_the_code_keeps_the_promise(promised):
    assert breaking_changes(promised, current()) == []


def test_the_promise_is_up_to_date(promised):
    """A compatible change also needs a new promise: python tools/contract.py save"""
    assert current() == promised


def schemas(contract):
    return contract["components"]["schemas"]


@pytest.mark.parametrize(("change", "expected"), [
    (lambda c: c["paths"].pop("/transfers"), "POST /transfers is gone"),
    (lambda c: c["paths"]["/movements"]["post"]["responses"].pop("409"), "POST /movements: the status 409 is gone"),
    (lambda c: schemas(c)["RecordedMovement"]["properties"].pop("balance"), "POST /movements 201: the field balance is gone"),
    (lambda c: schemas(c)["MovementLine"]["properties"].pop("by"), "GET /products/{sku}/movements 200: items: the field by is gone"),
    (lambda c: schemas(c)["BalanceLine"]["properties"]["quantity"].update(type="string"),
     "GET /products/{sku}/balances 200: balances: the type of quantity changed"),
    (lambda c: schemas(c)["NewTransfer"]["required"].append("driver"), "POST /transfers: the field driver is now required"),
    (lambda c: schemas(c)["NewTransfer"]["properties"]["quantity"].update(maximum=100), "POST /transfers: the maximum of quantity is now 100"),
    (lambda c: schemas(c)["NewTransfer"]["properties"].update(quantity={"type": "string"}),
     "POST /transfers: the type of quantity changed"),
    (lambda c: schemas(c)["NewMovement"]["properties"]["reason"]["enum"].remove("purchase"),
     "POST /movements: reason does not accept purchase any more"),
    (lambda c: c["paths"]["/reservations/{id}"]["get"]["parameters"][0].update(schema={"type": "string"}),
     "GET /reservations/{id}: the type of id changed"),
])
def test_a_breaking_change_is_found(promised, change, expected):
    new = copy.deepcopy(promised)
    change(new)
    assert breaking_changes(promised, new) == [expected]


@pytest.mark.parametrize("change", [
    lambda c: c["paths"].update({"/reports": {"get": {"responses": {}}}}),
    lambda c: schemas(c)["RecordedMovement"]["properties"].update(note={"type": "string"}),
    lambda c: schemas(c)["NewTransfer"]["properties"].update(note={"type": "string"}),
    lambda c: schemas(c)["NewTransfer"]["properties"]["quantity"].update(maximum=2_000_000),
])
def test_a_compatible_change_is_accepted(promised, change):
    new = copy.deepcopy(promised)
    change(new)
    assert breaking_changes(promised, new) == []
