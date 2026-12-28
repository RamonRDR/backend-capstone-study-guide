"""Reservations with a time limit. Time passes by changing the row, never by waiting."""
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import text

from app import stock
from tests.test_simultaneous import wait_for_someone_blocked
from tests.test_stock import refusal, sell, set_aside, units


def time_passes(engine, number):
    with engine.begin() as connection:
        connection.execute(text("UPDATE reservations SET expires_at = now() - interval '1 second' WHERE id = :id"), {"id": number})


@pytest.fixture
def expired(shop, engine):
    """20 of the 25 lamps were set aside, and nobody came."""
    number = set_aside(shop, 20).json()["id"]
    assert units(shop)[0] == (25, 5)
    time_passes(engine, number)
    return number


def test_time_gives_the_units_back_without_any_command(shop, expired):
    assert units(shop)[0] == (25, 25)
    assert shop.get(f"/reservations/{expired}").json()["state"] == "expired"
    assert sell(shop, 25).status_code == 201


@pytest.mark.parametrize("action", ["deliver", "release"])
def test_an_expired_reservation_cannot_be_closed(shop, expired, action):
    response = shop.post(f"/reservations/{expired}/{action}")
    assert refusal(response) == (409, "reservation-closed") and response.json()["state"] == "expired"
    assert units(shop)[0] == (25, 25)


def test_the_command_writes_each_one_once(shop, engine, expired):
    kept = set_aside(shop, 5).json()["id"]
    assert (stock.expire_reservations(engine), stock.expire_reservations(engine)) == (1, 0)
    assert units(shop)[0] == (25, 20) and shop.get(f"/reservations/{kept}").json()["state"] == "open"


def test_a_sale_that_waited_until_the_time_passed_receives_the_units(shop, engine):
    number = set_aside(shop, 20).json()["id"]
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text("SELECT quantity FROM balances FOR UPDATE"))
        sale = pool.submit(sell, shop, 25)
        try:
            wait_for_someone_blocked(first)
            first.execute(text("UPDATE reservations SET expires_at = clock_timestamp() WHERE id = :id"), {"id": number})
        finally:
            first.commit()
        assert sale.result(timeout=10).status_code == 201


def test_a_delivery_that_waited_too_long_is_refused(shop, engine):
    number = set_aside(shop, 20).json()["id"]
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text("SELECT id FROM reservations WHERE id = :id FOR UPDATE"), {"id": number})
        delivery = pool.submit(shop.post, f"/reservations/{number}/deliver")
        try:
            wait_for_someone_blocked(first)
            first.execute(text("UPDATE reservations SET expires_at = clock_timestamp() WHERE id = :id"), {"id": number})
        finally:
            first.commit()
        assert refusal(delivery.result(timeout=10)) == (409, "reservation-closed")
    assert units(shop)[0] == (25, 25)
