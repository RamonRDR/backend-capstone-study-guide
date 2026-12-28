"""The fixed tests of the challenge. North has 25 lamps and 65 cables, and no switch."""
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import select, text

from app import rules, stock
from app.access import Person
from app.models import Movement, User


@pytest.fixture
def ana(session):
    found = Person(*session.execute(select(User.id, User.username, User.role).filter_by(username="ana")).one())
    session.rollback()
    return found


def order(*lines):
    return [{"sku": sku, "quantity": quantity} for sku, quantity in lines]


def sold(session):
    """The lines that the history received after the 7 of the sample data."""
    session.rollback()
    return sorted(tuple(row) for row in session.execute(select(Movement.change, Movement.reason).order_by(Movement.id).offset(7)))


def units(session):
    session.rollback()
    return sorted(session.scalars(text("SELECT quantity FROM balances WHERE quantity > 0")))


def wait_for_someone_blocked(connection, seconds=5):
    """Ask PostgreSQL whether someone waits for this connection, in place of guessing a time to sleep."""
    waiting = text("SELECT count(*) FROM pg_locks WHERE NOT granted AND pg_backend_pid() = ANY(pg_blocking_pids(pid))")
    limit = time.monotonic() + seconds
    while time.monotonic() < limit:
        if connection.scalar(waiting):
            return
        time.sleep(0.01)
    raise AssertionError("nobody waited for the lock")


def test_the_whole_order_is_sold(session, engine, ana):
    answer = stock.sell_order(engine, ana, "NORTH", order(("LAMP-E27", 5), ("CABLE-10", 10)))
    assert answer == {"warehouse": "NORTH", "lines": [
        {"sku": "CABLE-10", "quantity": 10, "balance": 55}, {"sku": "LAMP-E27", "quantity": 5, "balance": 20}]}
    assert (units(session), sold(session)) == ([20, 55], [(-10, "sale"), (-5, "sale")])


@pytest.mark.parametrize("lines", [[("CABLE-10", 10), ("LAMP-E27", 26)], [("LAMP-E27", 1), ("SWITCH-1", 1)]])
def test_one_refused_line_refuses_the_order(session, engine, ana, lines):
    with pytest.raises(rules.NotEnoughUnits):
        stock.sell_order(engine, ana, "NORTH", order(*lines))
    assert (units(session), sold(session)) == ([25, 65], [])


def test_two_lines_of_one_product_are_one_sale(session, engine, ana):
    answer = stock.sell_order(engine, ana, "NORTH", order(("LAMP-E27", 5), ("LAMP-E27", 3)))
    assert answer["lines"] == [{"sku": "LAMP-E27", "quantity": 8, "balance": 17}]
    assert sold(session) == [(-8, "sale")]


def test_a_repeated_order_is_sold_once(session, engine, ana):
    first = stock.sell_order(engine, ana, "NORTH", order(("LAMP-E27", 5), ("CABLE-10", 10)), key="till-1-0042")
    second = stock.sell_order(engine, ana, "NORTH", order(("CABLE-10", 10), ("LAMP-E27", 5)), key="till-1-0042")
    assert first == second and units(session) == [20, 55]


def test_a_key_belongs_to_one_order(session, engine, ana):
    stock.sell_order(engine, ana, "NORTH", order(("LAMP-E27", 5)), key="till-1-0042")
    with pytest.raises(rules.KeyReused):
        stock.sell_order(engine, ana, "NORTH", order(("LAMP-E27", 6)), key="till-1-0042")
    assert units(session) == [20, 65]


def test_an_order_without_lines_is_refused(session, engine, ana):
    with pytest.raises(rules.InvalidRequest) as refusal:
        stock.sell_order(engine, ana, "NORTH", [])
    assert refusal.value.extra["errors"][0]["field"] == "lines"


@pytest.mark.parametrize("lines", [[("LAMP-E27", 0)], [("LAMP-E27", 5), ("LAMP-E27", -2)]])
def test_each_line_needs_at_least_one_unit(session, engine, ana, lines):
    with pytest.raises(rules.InvalidRequest):
        stock.sell_order(engine, ana, "NORTH", order(*lines))
    assert units(session) == [25, 65]


def test_the_rows_are_locked_in_the_order_of_the_codes(session, engine, ana):
    """The test holds the cables. The order must wait for them before it holds the lamps, or two orders could wait for ever."""
    lock = text("SELECT quantity FROM balances WHERE quantity = :quantity FOR UPDATE NOWAIT")
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(lock, {"quantity": 65})
        second = pool.submit(stock.sell_order, engine, ana, "NORTH", order(("LAMP-E27", 5), ("CABLE-10", 10)))
        try:
            wait_for_someone_blocked(first)
            first.execute(lock, {"quantity": 25})
        finally:
            first.rollback()
        second.result(timeout=10)
    assert units(session) == [20, 55]
