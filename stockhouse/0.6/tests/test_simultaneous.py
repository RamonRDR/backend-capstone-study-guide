"""Requests that meet. The first tests decide the order themselves, so they do not depend on luck."""
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import text

LAMP = {"sku": "LAMP-E27", "warehouse": "NORTH"}
BALANCE = "FROM balances WHERE product_id = (SELECT id FROM products WHERE sku = 'LAMP-E27') AND quantity = 25 FOR UPDATE"


def lamps(shop):
    line = shop.get("/products/LAMP-E27/balances").json()["balances"][0]
    return line["quantity"], line["available"]


def together(count, work):
    with ThreadPoolExecutor(count) as pool:
        return list(pool.map(work, range(count)))


def wait_for_someone_blocked(connection, seconds=5):
    """Ask PostgreSQL whether a request waits for this connection, in place of guessing a time to sleep."""
    # pg_locks is read again each time. pg_stat_activity would repeat its first answer until the transaction ends.
    waiting = text("SELECT count(*) FROM pg_locks WHERE NOT granted AND pg_backend_pid() = ANY(pg_blocking_pids(pid))")
    limit = time.monotonic() + seconds
    while time.monotonic() < limit:
        if connection.scalar(waiting):
            return
        time.sleep(0.01)
    raise AssertionError("nobody waited for the lock")


@pytest.mark.parametrize(("path", "body"), [
    ("/movements", LAMP | {"reason": "sale", "quantity": 10}),
    ("/transfers", {"sku": "LAMP-E27", "origin": "NORTH", "destination": "SOUTH", "quantity": 10}),
    ("/reservations", LAMP | {"quantity": 10, "reference": "ORDER-7"})])
def test_a_request_waits_and_then_sees_the_new_balance(shop, engine, path, body):
    """The first seller took 20 of the 25 lamps and did not finish. The second one must not decide with the old 25."""
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        assert first.scalar(text("SELECT quantity " + BALANCE)) == 25
        second = pool.submit(shop.post, path, json=body)
        try:
            wait_for_someone_blocked(first)
            first.execute(text("UPDATE balances SET quantity = 5 WHERE quantity = 25"))
            first.execute(text("INSERT INTO movements (product_id, warehouse_id, change, reason) "
                               "SELECT product_id, warehouse_id, -20, 'sale' FROM balances WHERE quantity = 5"))
        finally:
            first.commit()
        response = second.result(timeout=10)
    assert (response.status_code, response.json().get("available")) == (409, 5)


def test_twenty_sellers_and_five_units(shop):
    """Q1, as Marina would see it."""
    shop.post("/movements", json=LAMP | {"reason": "sale", "quantity": 20})
    codes = together(20, lambda _: shop.post("/movements", json=LAMP | {"reason": "sale", "quantity": 1}).status_code)
    assert (codes.count(201), codes.count(409)) == (5, 15) and lamps(shop) == (0, 0)


def test_the_same_key_twenty_times_at_once(shop):
    key = {"Idempotency-Key": "till-1-0044"}
    answers = together(20, lambda _: shop.post("/movements", json=LAMP | {"reason": "sale", "quantity": 1}, headers=key).json()["id"])
    assert len(set(answers)) == 1 and lamps(shop) == (24, 24)


def test_opposite_transfers_do_not_block_each_other(shop, engine):
    def move(number, quantity=1):
        origin, destination = ("NORTH", "SOUTH") if number % 2 else ("SOUTH", "NORTH")
        return shop.post("/transfers", json={"sku": "LAMP-E27", "origin": origin, "destination": destination, "quantity": quantity})

    assert move(1, 12).status_code == 201
    lock = "SELECT quantity FROM balances WHERE quantity = :quantity FOR UPDATE NOWAIT"
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text(lock), {"quantity": 13})  # North
        second = pool.submit(move, 2)
        try:
            wait_for_someone_blocked(first)
            # The one from South waits for North too. If it already held South, two opposite transfers could wait for ever.
            first.execute(text(lock), {"quantity": 12})
        finally:
            first.rollback()
        assert second.result(timeout=10).status_code == 201
    assert [one.status_code for one in together(20, move)] == [201] * 20 and lamps(shop) == (14, 14)


def test_a_reservation_is_delivered_once_by_twenty_requests(shop, engine):
    """The test plays the first of the twenty, so the others always meet it, and do not depend on luck."""
    # Only 5 of the 25 lamps: with 20, a second delivery would be refused by the stock, and hide a missing lock.
    number = shop.post("/reservations", json=LAMP | {"quantity": 5, "reference": "ORDER-7"}).json()["id"]
    with ThreadPoolExecutor(19) as pool, engine.connect() as first:
        first.execute(text("UPDATE reservations SET state = 'delivered' WHERE id = :number"), {"number": number})
        others = [pool.submit(shop.post, f"/reservations/{number}/deliver") for _ in range(19)]
        try:
            wait_for_someone_blocked(first)
        finally:
            first.commit()
        codes = [other.result(timeout=20).status_code for other in others]
    assert codes == [409] * 19 and lamps(shop) == (25, 25)
