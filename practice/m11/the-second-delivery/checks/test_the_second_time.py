"""The fixed tests of the challenge. In the simultaneous ones, the test itself decides who comes first."""
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import text

ACTIONS = {"release": "released", "deliver": "delivered"}


@pytest.fixture
def number(shop):
    """5 of the 25 lamps of North are set aside, so that the shelf never refuses a second delivery."""
    body = {"sku": "LAMP-E27", "warehouse": "NORTH", "quantity": 5, "reference": "ORDER-7"}
    return shop.post("/reservations", json=body).json()["id"]


def lamps(shop):
    line = shop.get("/products/LAMP-E27/balances").json()["balances"][0]
    return line["quantity"], line["available"]


def lines(shop):
    return len(shop.get("/products/LAMP-E27/movements").json()["items"])


def wait_for_someone_blocked(connection, seconds=5):
    """Ask PostgreSQL whether someone waits for this connection, in place of guessing a time to sleep."""
    waiting = text("SELECT count(*) FROM pg_locks WHERE NOT granted AND pg_backend_pid() = ANY(pg_blocking_pids(pid))")
    limit = time.monotonic() + seconds
    while time.monotonic() < limit:
        if connection.scalar(waiting):
            return
        time.sleep(0.01)
    raise AssertionError("nobody waited for the lock")


def after_another(shop, engine, number, state, action):
    """Someone closed the reservation and did not finish. The request arrives and waits, and only then the other one ends."""
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text("UPDATE reservations SET state = :state WHERE id = :number"), {"state": state, "number": number})
        second = pool.submit(shop.post, f"/reservations/{number}/{action}")
        try:
            wait_for_someone_blocked(first)
        finally:
            first.commit()
        return second.result(timeout=10)


@pytest.mark.parametrize("action", ACTIONS)
def test_the_same_action_again_gives_the_same_answer(shop, number, action):
    first, second = (shop.post(f"/reservations/{number}/{action}") for _ in range(2))
    assert first.status_code == second.status_code == 200
    assert first.json() == second.json() and second.json()["state"] == ACTIONS[action]


def test_a_delivery_repeated_three_times_sells_once(shop, number):
    for _ in range(3):
        shop.post(f"/reservations/{number}/deliver")
    assert (lamps(shop), lines(shop)) == ((20, 20), 6)


@pytest.mark.parametrize("action", ACTIONS)
def test_the_first_person_stays_as_the_one_who_closed(session, shop, as_seller, number, action):
    shop.post(f"/reservations/{number}/{action}", headers=as_seller)
    shop.post(f"/reservations/{number}/{action}")
    closed = "SELECT username FROM users JOIN reservations ON users.id = closed_by"
    assert session.scalar(text(closed)) == "ana"


@pytest.mark.parametrize(("first", "second"), [("release", "deliver"), ("deliver", "release")])
def test_the_other_action_is_still_refused(shop, number, first, second):
    shop.post(f"/reservations/{number}/{first}")
    before = lamps(shop)
    answer = shop.post(f"/reservations/{number}/{second}")
    assert (answer.status_code, answer.json().get("state")) == (409, ACTIONS[first]) and lamps(shop) == before


def test_two_deliveries_that_arrive_together_sell_once(shop, engine, number):
    answer = after_another(shop, engine, number, "delivered", "deliver")
    # The first one did only half of a delivery, so the 25 lamps are still here when the second one sells nothing.
    assert (answer.status_code, lamps(shop), lines(shop)) == (200, (25, 25), 5)


def test_a_delivery_that_arrives_with_a_release_is_refused(shop, engine, number):
    answer = after_another(shop, engine, number, "released", "deliver")
    assert (answer.status_code, lamps(shop), lines(shop)) == (409, (25, 25), 5)
