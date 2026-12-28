"""The fixed tests of the challenge. North has 25 lamps, and the history of the sample data has 7 lines."""
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import select, text

from app import rules, stock
from app.access import Person
from app.models import Movement, User

BALANCE = """
SELECT quantity FROM balances AS b JOIN products AS p ON p.id = b.product_id JOIN warehouses AS w ON w.id = b.warehouse_id
WHERE p.sku = :sku AND w.code = :code
"""


def person(session, username="marina"):
    found = Person(*session.execute(select(User.id, User.username, User.role).filter_by(username=username)).one())
    session.rollback()
    return found


def state(session, sku="LAMP-E27", code="NORTH"):
    """The balance now, and the number of lines in the whole history."""
    session.rollback()
    return session.scalar(text(BALANCE), {"sku": sku, "code": code}), len(session.scalars(select(Movement.id)).all())


def wait_for_someone_blocked(connection, seconds=5):
    """Ask PostgreSQL whether someone waits for this connection, in place of guessing a time to sleep."""
    waiting = text("SELECT count(*) FROM pg_locks WHERE NOT granted AND pg_backend_pid() = ANY(pg_blocking_pids(pid))")
    limit = time.monotonic() + seconds
    while time.monotonic() < limit:
        if connection.scalar(waiting):
            return
        time.sleep(0.01)
    raise AssertionError("nobody waited for the lock")


def test_a_count_becomes_one_correction_with_its_author(session, engine):
    marina = person(session)
    answer = stock.record_count(engine, marina, "LAMP-E27", "NORTH", counted=22, seen=25)
    assert answer == {"sku": "LAMP-E27", "warehouse": "NORTH", "change": -3, "balance": 22}
    assert state(session) == (22, 8)
    newest = session.execute(select(Movement.change, Movement.reason, Movement.user_id).order_by(Movement.id.desc())).first()
    assert newest == (-3, "correction", marina.id)


def test_the_right_number_records_nothing(session, engine):
    answer = stock.record_count(engine, person(session), "LAMP-E27", "NORTH", counted=25, seen=25)
    assert (answer["change"], answer["balance"]) == (0, 25) and state(session) == (25, 7)


def test_a_shelf_that_never_had_the_product_can_be_counted(session, engine):
    answer = stock.record_count(engine, person(session), "SWITCH-1", "SOUTH", counted=4, seen=0)
    assert answer["change"] == 4 and state(session, "SWITCH-1", "SOUTH") == (4, 8)


def test_an_old_number_on_the_screen_is_refused(session, engine):
    with pytest.raises(rules.BalanceChanged) as refusal:
        stock.record_count(engine, person(session), "LAMP-E27", "NORTH", counted=22, seen=30)
    assert refusal.value.extra == {"balance": 25} and state(session) == (25, 7)


def test_a_sale_that_ends_during_the_count_is_not_erased(session, engine):
    """The sale took 5 lamps and did not finish. The count arrives with the old 25, and must wait for the new number."""
    marina = person(session)
    with ThreadPoolExecutor(1) as pool, engine.connect() as sale:
        sale.execute(text("SELECT quantity FROM balances WHERE quantity = 25 FOR UPDATE"))
        count = pool.submit(stock.record_count, engine, marina, "LAMP-E27", "NORTH", counted=22, seen=25)
        try:
            wait_for_someone_blocked(sale)
            sale.execute(text("UPDATE balances SET quantity = 20 WHERE quantity = 25"))
        finally:
            sale.commit()
        with pytest.raises(rules.BalanceChanged) as refusal:
            count.result(timeout=10)
    assert refusal.value.extra == {"balance": 20} and state(session) == (20, 7)


def test_units_set_aside_cannot_disappear(session, engine):
    marina = person(session)
    stock.reserve(engine, marina, "LAMP-E27", "NORTH", 20, "ORDER-7")
    with pytest.raises(rules.NotEnoughUnits):
        stock.record_count(engine, marina, "LAMP-E27", "NORTH", counted=19, seen=25)
    assert state(session) == (25, 7)


def test_only_a_manager_counts(session, engine):
    with pytest.raises(rules.NotAllowed):
        stock.record_count(engine, person(session, "ana"), "LAMP-E27", "NORTH", counted=22, seen=25)
    assert state(session) == (25, 7)


def test_a_count_below_zero_makes_no_sense(session, engine):
    with pytest.raises(rules.InvalidRequest) as refusal:
        stock.record_count(engine, person(session), "LAMP-E27", "NORTH", counted=-1, seen=25)
    assert refusal.value.extra["errors"][0]["field"] == "counted"
