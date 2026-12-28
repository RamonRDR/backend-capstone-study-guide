"""The fixed tests of the project. Time passes by changing the row, and the tests decide who arrives first."""
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from alembic import command
from sqlalchemy import text

from app import stock
from app.database import build_engine
from app.settings import DATABASE_URL
from tests.test_simultaneous import wait_for_someone_blocked
from tools.contract import PROMISED, breaking_changes, current

LAMP = {"sku": "LAMP-E27", "warehouse": "NORTH"}
OLD_DATA = """
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'LED lamp E27');
INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North');
INSERT INTO reservations (product_id, warehouse_id, quantity, reference, state, created_at)
VALUES (1, 1, 5, 'ORDER-1', 'open', now() - interval '30 days'), (1, 1, 5, 'ORDER-2', 'released', now() - interval '30 days');
"""


def refusal(response):
    return response.status_code, response.json()["type"].removeprefix("/problems/")


def set_aside(shop, quantity=20, **more):
    response = shop.post("/reservations", json=LAMP | {"quantity": quantity, "reference": "ORDER-7"} | more)
    assert response.status_code == 201
    return response.json()


def lamps(shop):
    line = shop.get("/products/LAMP-E27/balances").json()["balances"][0]
    return line["quantity"], line["available"]


def movements(shop):
    return len(shop.get("/products/LAMP-E27/movements").json()["items"])


@pytest.fixture
def expired(shop, engine):
    """20 of the 25 lamps were set aside, and their time has passed."""
    number = set_aside(shop)["id"]
    with engine.begin() as connection:
        connection.execute(text("UPDATE reservations SET expires_at = now() - interval '1 second' WHERE id = :id"), {"id": number})
    return number


@pytest.mark.parametrize(("more", "hours"), [({}, 48), ({"hours": 1}, 1), ({"hours": 168}, 168)])
def test_a_reservation_says_when_it_expires(shop, session, more, hours):
    answer = set_aside(shop, **more)
    now = session.scalar(text("SELECT now()"))
    until = datetime.fromisoformat(answer["expires_at"])
    assert abs(until - now - timedelta(hours=hours)) < timedelta(minutes=2)
    again = shop.get(f"/reservations/{answer['id']}").json()
    assert (again["state"], datetime.fromisoformat(again["expires_at"])) == ("open", until)


@pytest.mark.parametrize("hours", [0, -1, 169, "48", None])
def test_a_number_of_hours_that_makes_no_sense_is_refused(shop, hours):
    response = shop.post("/reservations", json=LAMP | {"quantity": 1, "reference": "ORDER-7", "hours": hours})
    assert refusal(response) == (422, "invalid-request")
    assert response.json()["errors"][0]["field"] == "hours"


def test_when_the_time_passes_the_units_are_available_everywhere(shop, expired):
    assert lamps(shop) == (25, 25)
    line = next(one for one in shop.get("/products").json()["items"] if one["sku"] == "LAMP-E27")
    assert (line["quantity"], line["available"]) == (25, 25)
    assert shop.get(f"/reservations/{expired}").json()["state"] == "expired"


@pytest.mark.parametrize(("path", "body"), [
    ("/movements", LAMP | {"reason": "sale", "quantity": 25}),
    ("/transfers", {"sku": "LAMP-E27", "origin": "NORTH", "destination": "SOUTH", "quantity": 25}),
    ("/reservations", LAMP | {"quantity": 25, "reference": "ORDER-8"})])
def test_when_the_time_passes_the_units_can_leave(shop, expired, path, body):
    assert shop.post(path, json=body).status_code == 201


@pytest.mark.parametrize("action", ["deliver", "release"])
def test_an_expired_reservation_cannot_be_closed(shop, expired, action):
    before = movements(shop)
    response = shop.post(f"/reservations/{expired}/{action}")
    assert refusal(response) == (409, "reservation-closed") and response.json()["state"] == "expired"
    assert (lamps(shop), movements(shop)) == ((25, 25), before)


def test_a_reservation_with_time_left_works_as_before(shop):
    first, second = set_aside(shop, 5)["id"], set_aside(shop, 5)["id"]
    assert lamps(shop) == (25, 15)
    assert shop.post(f"/reservations/{first}/deliver").json()["state"] == "delivered"
    assert shop.post(f"/reservations/{second}/release").json()["state"] == "released"
    assert lamps(shop) == (20, 20)


def test_the_function_writes_each_expired_reservation_once(shop, session, engine, expired):
    kept = set_aside(shop, 5)["id"]
    before = movements(shop)
    assert (stock.expire_reservations(engine), stock.expire_reservations(engine)) == (1, 0)
    session.rollback()
    states = {row.id: row.state for row in session.execute(text("SELECT id, state FROM reservations"))}
    assert states == {expired: "expired", kept: "open"}
    assert (lamps(shop), movements(shop)) == ((25, 20), before)


def test_the_command_says_how_many(expired, url, monkeypatch):
    monkeypatch.setenv(DATABASE_URL, url)
    root = Path(__file__).resolve().parents[1]
    done = subprocess.run([sys.executable, "-m", "app.expire"], cwd=root, capture_output=True, text=True, encoding="utf-8")
    assert (done.returncode, done.stdout.strip()) == (0, "1 reservations expired.")


@pytest.mark.parametrize("action", ["deliver", "release"])
def test_a_request_that_waited_past_the_time_is_refused(shop, engine, action):
    """The request began in time. While it waited for the reservation, the time passed."""
    number, before = set_aside(shop)["id"], movements(shop)
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text("SELECT id FROM reservations WHERE id = :id FOR UPDATE"), {"id": number})
        second = pool.submit(shop.post, f"/reservations/{number}/{action}")
        try:
            wait_for_someone_blocked(first)
            first.execute(text("UPDATE reservations SET expires_at = clock_timestamp() WHERE id = :id"), {"id": number})
        finally:
            first.commit()
        response = second.result(timeout=10)
    assert refusal(response) == (409, "reservation-closed") and response.json()["state"] == "expired"
    assert (lamps(shop), movements(shop)) == ((25, 25), before)


@pytest.mark.parametrize(("path", "body"), [
    ("/movements", LAMP | {"reason": "sale", "quantity": 25}),
    ("/transfers", {"sku": "LAMP-E27", "origin": "NORTH", "destination": "SOUTH", "quantity": 25}),
    ("/reservations", LAMP | {"quantity": 25, "reference": "ORDER-8"})])
def test_who_waited_past_the_time_receives_the_units(shop, engine, path, body):
    """The request began before the time. While it waited for the balance, the time passed."""
    number = set_aside(shop)["id"]
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text("SELECT quantity FROM balances FOR UPDATE"))
        second = pool.submit(shop.post, path, json=body)
        try:
            wait_for_someone_blocked(first)
            first.execute(text("UPDATE reservations SET expires_at = clock_timestamp() WHERE id = :id"), {"id": number})
        finally:
            first.commit()
        assert second.result(timeout=10).status_code == 201


def test_the_function_does_not_touch_what_a_delivery_is_closing(shop, session, engine, expired):
    """The test plays a delivery that got the row first. The function waits for it, or skips the row, and both are right."""
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text("UPDATE reservations SET state = 'delivered' WHERE id = :id"), {"id": expired})
        second = pool.submit(stock.expire_reservations, engine)
        waiting = text("SELECT count(*) FROM pg_locks WHERE NOT granted AND pg_backend_pid() = ANY(pg_blocking_pids(pid))")
        limit = time.monotonic() + 5
        while not second.done() and not first.scalar(waiting) and time.monotonic() < limit:
            time.sleep(0.01)
        first.commit()
        assert second.result(timeout=10) == 0
    session.rollback()
    assert session.scalar(text("SELECT state FROM reservations")) == "delivered"


def test_old_reservations_and_the_previous_version_receive_48_hours(alembic, empty_url):
    engine = build_engine(empty_url)
    try:
        command.upgrade(alembic, "0004")
        with engine.begin() as connection:
            connection.execute(text(OLD_DATA))
        command.upgrade(alembic, "head")
        command.check(alembic)
        with engine.begin() as connection:
            connection.execute(text("INSERT INTO reservations (product_id, warehouse_id, quantity, reference) VALUES (1, 1, 5, 'ORDER-3')"))
            left = connection.execute(text("SELECT expires_at - now() FROM reservations WHERE state = 'open' ORDER BY id")).scalars().all()
        assert len(left) == 2 and all(timedelta(hours=47) < one <= timedelta(hours=48) for one in left)
        command.downgrade(alembic, "0004")
        with engine.connect() as connection:
            assert [tuple(row) for row in connection.execute(text("SELECT reference, state FROM reservations ORDER BY id"))] == [
                ("ORDER-1", "open"), ("ORDER-2", "released"), ("ORDER-3", "open")]
    finally:
        engine.dispose()


def test_what_was_promised_before_still_works():
    assert breaking_changes(json.loads(PROMISED.read_text(encoding="utf-8")), current()) == []
