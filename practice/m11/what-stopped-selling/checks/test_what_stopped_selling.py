"""The fixed tests of the challenge. Each expected line was counted by hand."""
from pathlib import Path

from sqlalchemy import text

QUERY = Path(__file__).resolve().parents[1] / "queries/what-stopped-selling.sql"
PLACE = "FROM products AS p, warehouses AS w WHERE p.sku = :sku AND w.code = :code"


def answer(session):
    return [tuple(row) for row in session.execute(text(QUERY.read_text(encoding="utf-8")))]


def record(session, sku, change, reason, moment, warehouse="NORTH"):
    """A movement of the past, with its balance."""
    values = {"sku": sku, "code": warehouse, "change": change, "reason": reason, "moment": moment}
    session.execute(text("INSERT INTO movements (product_id, warehouse_id, change, reason, created_at) SELECT p.id, w.id, "
                         "CAST(:change AS integer), :reason, CAST(:moment AS timestamptz) " + PLACE), values)
    session.execute(text("INSERT INTO balances SELECT p.id, w.id, 0 " + PLACE + " ON CONFLICT DO NOTHING"), values)
    session.execute(text("UPDATE balances SET quantity = quantity + :change "
                         "WHERE (product_id, warehouse_id) = (SELECT p.id, w.id " + PLACE + ")"), values)


def test_the_units_of_the_sample_data(session):
    assert answer(session) == [("LAMP-E27", 25, "2026-11-20")]


def test_the_units_of_two_warehouses_are_added_once(session):
    record(session, "LAMP-E27", 7, "purchase", "2026-12-01T09:00:00Z", "SOUTH")
    assert [line[:2] for line in answer(session)] == [("LAMP-E27", 32)]


def test_a_product_that_was_never_sold_comes_first(session):
    record(session, "SWITCH-1", 8, "purchase", "2026-11-05T09:00:00Z")
    lines = answer(session)
    assert lines[:1] == [("SWITCH-1", 8, None)] and [line[0] for line in lines] == ["SWITCH-1", "LAMP-E27"]


def test_an_old_sale_does_not_hide_a_recent_one(session):
    record(session, "CABLE-10", -1, "sale", "2026-11-10T09:00:00Z")
    assert "CABLE-10" not in [line[0] for line in answer(session)]


def test_a_sale_in_the_first_second_of_the_day_counts(session):
    record(session, "LAMP-E27", -1, "sale", "2026-11-25T00:00:00Z")
    assert answer(session) == []


def test_a_transfer_and_a_correction_are_not_sales(session):
    record(session, "LAMP-E27", -5, "transfer", "2026-12-01T09:00:00Z")
    record(session, "LAMP-E27", 5, "transfer", "2026-12-01T09:00:00Z", "SOUTH")
    record(session, "LAMP-E27", -1, "correction", "2026-12-02T09:00:00Z")
    assert [(line[0], line[2]) for line in answer(session)] == [("LAMP-E27", "2026-11-20")]


def test_a_product_without_units_does_not_appear(session):
    record(session, "SWITCH-1", 5, "purchase", "2026-11-05T09:00:00Z")
    record(session, "SWITCH-1", -5, "sale", "2026-11-06T09:00:00Z")
    assert "SWITCH-1" not in [line[0] for line in answer(session)]
