"""The fixed tests of the project. "The previous version" is the SQL that Stockhouse 1.0 sends."""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.database import build_engine
from app.main import create_app
from app.seed import seed
from app.settings import Settings
from tests.conftest import token_for
from tests.test_simultaneous import wait_for_someone_blocked
from tools.contract import PROMISED, breaking_changes, current

LAMPS = "SELECT p.id, w.id FROM products AS p, warehouses AS w WHERE p.sku = 'LAMP-E27' AND w.code = 'NORTH'"
OLD_INSERT = text("INSERT INTO reservations (product_id, warehouse_id, quantity, reference, created_by) VALUES "
                  "(:product, :warehouse, :quantity, :reference, NULL) RETURNING id")
OLD_READ = text("SELECT r.id, p.sku, w.code, r.quantity, r.reference, r.state FROM reservations AS r "
                "JOIN products AS p ON p.id = r.product_id JOIN warehouses AS w ON w.id = r.warehouse_id "
                "WHERE r.id = :id FOR UPDATE OF r")
OLD_CLOSE = text("UPDATE reservations SET state = 'released', closed_by = NULL WHERE id = :id")
LINKS = text("SELECT r.quantity, o.number FROM reservations AS r JOIN orders AS o ON o.id = r.order_id ORDER BY r.quantity")
TYPED = [(1, "ORDER-7", "open"), (2, " order-7 ", "released"), (3, "Order-7", "delivered"), (4, "ORDER-8", "open"),
         (5, "   ", "open"), (6, "", "released"), (7, "blue bag", "open")]
EXPECTED = [(1, "ORDER-7"), (2, "ORDER-7"), (3, "ORDER-7"), (4, "ORDER-8"), (5, "NO-NUMBER"), (6, "NO-NUMBER"), (7, "BLUE BAG")]


def rows(connection, statement):
    return [tuple(row) for row in connection.execute(statement if not isinstance(statement, str) else text(statement))]


def old_insert(connection, quantity, reference):
    product, warehouse = connection.execute(text(LAMPS)).one()
    return connection.scalar(OLD_INSERT, {"product": product, "warehouse": warehouse, "quantity": quantity, "reference": reference})


@pytest.fixture
def shelf(alembic, empty_url):
    """The database of version 1.0, with months of strange reservations."""
    engine = build_engine(empty_url)
    command.upgrade(alembic, "0004")
    with Session(engine) as session, session.begin():
        seed(session)
        session.execute(text((Path(__file__).resolve().parents[1] / "strange-reservations.sql").read_text(encoding="utf-8")))
    yield engine
    engine.dispose()


@pytest.fixture
def between(shelf, alembic, empty_url):
    """The new version of the service, after the first step, with the previous one still running."""
    command.upgrade(alembic, "0005")
    with TestClient(create_app(Settings(empty_url))) as client:
        with Session(shelf) as session:
            client.headers["Authorization"] = "Bearer " + token_for(session, "marina")
        yield client


def reserve(client, reference, quantity=1):
    body = {"sku": "LAMP-E27", "warehouse": "NORTH", "quantity": quantity, "reference": reference}
    return client.post("/reservations", json=body)


def test_every_old_reservation_receives_its_order(shelf, alembic):
    command.upgrade(alembic, "0005")
    with shelf.connect() as connection:
        assert rows(connection, LINKS) == EXPECTED
        assert sorted(rows(connection, "SELECT number FROM orders")) == [("BLUE BAG",), ("NO-NUMBER",), ("ORDER-7",), ("ORDER-8",)]


def test_the_first_step_changes_nothing_that_the_previous_version_reads(shelf, alembic):
    command.upgrade(alembic, "0005")
    with shelf.connect() as connection:
        assert rows(connection, "SELECT quantity, reference, state FROM reservations ORDER BY quantity") == TYPED


def test_the_previous_version_still_writes_reads_and_closes(shelf, alembic):
    command.upgrade(alembic, "0005")
    with shelf.begin() as connection:
        number = old_insert(connection, 2, "order-9")
        assert tuple(connection.execute(OLD_READ, {"id": number}).one()) == (number, "LAMP-E27", "NORTH", 2, "order-9", "open")
        connection.execute(OLD_CLOSE, {"id": number})


@pytest.mark.parametrize(("typed", "number"), [("order-9 ", "ORDER-9"), ("ORDER-7", "ORDER-7"), ("  ", "NO-NUMBER")])
def test_the_new_version_sees_what_the_previous_one_writes(between, shelf, typed, number):
    with shelf.begin() as connection:
        reservation = old_insert(connection, 2, typed)
    response = between.get(f"/reservations/{reservation}")
    assert (response.status_code, response.json()["reference"]) == (200, number)
    assert between.post(f"/reservations/{reservation}/deliver").json()["state"] == "delivered"


def test_the_previous_version_sees_what_the_new_one_writes(between, shelf):
    response = reserve(between, " order-9 ", 3)
    assert (response.status_code, response.json()["reference"]) == (201, "ORDER-9")
    with shelf.begin() as connection:
        found = connection.execute(OLD_READ, {"id": response.json()["id"]}).one()
    assert tuple(found[1:]) == ("LAMP-E27", "NORTH", 3, "ORDER-9", "open")


def test_both_versions_write_the_same_new_order_at_once(between, shelf):
    """The test plays the previous version, and does not finish before the new one waits for it."""
    with ThreadPoolExecutor(1) as pool, shelf.connect() as first:
        old_insert(first, 1, "ORDER-9")
        second = pool.submit(reserve, between, "order-9")
        try:
            wait_for_someone_blocked(first)
        finally:
            first.commit()
        assert second.result(timeout=10).status_code == 201
    with shelf.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM orders WHERE number = 'ORDER-9'")) == 1


def test_the_new_version_works_after_the_last_step_too(between, shelf, alembic):
    before = reserve(between, "ORDER-9").json()["id"]
    command.upgrade(alembic, "0006")
    assert between.get("/ready").json() == {"status": "ready"}
    assert between.get(f"/reservations/{before}").json()["reference"] == "ORDER-9"
    after = reserve(between, "order-9 ").json()
    assert after["reference"] == "ORDER-9"
    assert between.post(f"/reservations/{after['id']}/release").json()["state"] == "released"


def test_the_last_step_keeps_every_link_and_removes_the_column(shelf, alembic):
    command.upgrade(alembic, "0006")
    with shelf.connect() as connection:
        assert rows(connection, LINKS) == EXPECTED
        assert "reference" not in [column["name"] for column in inspect(connection).get_columns("reservations")]
    command.check(alembic)


@pytest.mark.parametrize("damage", [
    "UPDATE reservations SET order_id = NULL WHERE quantity IN (1, 4)",
    "UPDATE reservations SET order_id = (SELECT id FROM orders WHERE number = 'BLUE BAG') WHERE quantity IN (1, 4)"])
def test_the_last_step_refuses_when_something_was_not_copied(shelf, alembic, damage):
    command.upgrade(alembic, "0005")
    with shelf.begin() as connection:
        connection.execute(text(damage))
    with pytest.raises(Exception) as refusal:
        command.upgrade(alembic, "0006")
    assert re.search(r"\b2\b", str(refusal.value)), "the message must say how many reservations are wrong"
    with shelf.connect() as connection:
        assert connection.scalar(text("SELECT version_num FROM alembic_version")) == "0005"
        assert rows(connection, "SELECT quantity, reference, state FROM reservations ORDER BY quantity") == TYPED


def test_after_going_back_one_step_the_previous_version_works_again(shelf, alembic):
    command.upgrade(alembic, "0006")
    command.downgrade(alembic, "0005")
    with shelf.begin() as connection:
        assert rows(connection, "SELECT quantity, reference FROM reservations ORDER BY quantity") == EXPECTED
        number = old_insert(connection, 8, "order-9")
        assert connection.execute(OLD_READ, {"id": number}).one().reference == "order-9"
        assert rows(connection, LINKS)[-1] == (8, "ORDER-9")


def test_after_going_back_from_the_first_step_the_text_is_as_it_was_typed(shelf, alembic):
    command.upgrade(alembic, "0005")
    command.downgrade(alembic, "0004")
    with shelf.connect() as connection:
        assert rows(connection, "SELECT quantity, reference, state FROM reservations ORDER BY quantity") == TYPED
        assert "orders" not in inspect(connection).get_table_names()


def test_what_was_promised_before_still_works():
    assert breaking_changes(json.loads(PROMISED.read_text(encoding="utf-8")), current()) == []
