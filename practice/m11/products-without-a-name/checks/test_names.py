"""The fixed tests of the challenge. The database already has products from before the rule."""
import pytest
from alembic import command
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.database import build_engine

OLD_DATA = """
INSERT INTO products (sku, name) VALUES
('LAMP-E27', 'LED lamp E27'), ('PLUG-3', ''), ('PLUG-4', '   '), ('TAPE-1', ' Tape,  black '), ('WIRE-2', '');
INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North');
INSERT INTO balances VALUES (2, 1, 8);
INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (2, 1, 8, 'purchase');
"""


@pytest.fixture
def old_shop(alembic, empty_url):
    """The tables of 1.0, with three products that nobody named. Only one of them has a history."""
    command.upgrade(alembic, "0004")
    engine = build_engine(empty_url)
    with engine.begin() as connection:
        connection.execute(text(OLD_DATA))
    yield engine
    engine.dispose()


def names(engine):
    with engine.connect() as connection:
        return {sku: name for sku, name in connection.execute(text("SELECT sku, name FROM products"))}


def test_no_product_disappears(alembic, old_shop):
    command.upgrade(alembic, "head")
    assert sorted(names(old_shop)) == ["LAMP-E27", "PLUG-3", "PLUG-4", "TAPE-1", "WIRE-2"]


def test_a_product_without_a_name_receives_its_code(alembic, old_shop):
    command.upgrade(alembic, "head")
    found = names(old_shop)
    assert [found.get(sku) for sku in ("PLUG-3", "PLUG-4", "WIRE-2")] == ["PLUG-3", "PLUG-4", "WIRE-2"]


def test_the_other_names_stay_as_someone_wrote_them(alembic, old_shop):
    command.upgrade(alembic, "head")
    found = names(old_shop)
    assert (found["LAMP-E27"], found["TAPE-1"]) == ("LED lamp E27", " Tape,  black ")


@pytest.mark.parametrize("name", ["", "    "])
def test_the_database_refuses_a_new_one(alembic, old_shop, name):
    command.upgrade(alembic, "head")
    with pytest.raises(IntegrityError) as error, old_shop.begin() as connection:
        connection.execute(text("INSERT INTO products (sku, name) VALUES ('NEW-1', :name)"), {"name": name})
    assert error.value.orig.diag.constraint_name == "products_name_has_text"


def test_going_back_takes_only_the_rule_away(alembic, old_shop):
    command.upgrade(alembic, "head")
    before = names(old_shop)
    command.downgrade(alembic, "0004")
    with old_shop.begin() as connection:
        connection.execute(text("INSERT INTO products (sku, name) VALUES ('NEW-1', '')"))
    assert names(old_shop) == before | {"NEW-1": ""}


@pytest.mark.parametrize("name", ["", "    "])
def test_the_service_says_which_field_is_wrong(shop, name):
    answer = shop.post("/products", json={"sku": "NEW-1", "name": name})
    assert (answer.status_code, [error["field"] for error in answer.json().get("errors", [])]) == (422, ["name"])


def test_a_product_with_a_name_still_enters(shop):
    answer = shop.post("/products", json={"sku": "NEW-1", "name": "Tape, 2 cm"})
    assert (answer.status_code, answer.json()) == (201, {"sku": "NEW-1", "name": "Tape, 2 cm"})
