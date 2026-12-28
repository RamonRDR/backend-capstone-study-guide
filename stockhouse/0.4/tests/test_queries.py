from pathlib import Path

import pytest
from sqlalchemy import text

QUERIES = Path(__file__).resolve().parents[1] / "queries"


def run(session, name):
    return [tuple(row) for row in session.execute(text((QUERIES / name).read_text(encoding="utf-8")))]


@pytest.mark.parametrize(("name", "expected"), [
    ("where-is-everything.sql", [("CABLE-10", "NORTH", 65), ("CABLE-10", "SOUTH", 0), ("LAMP-E27", "NORTH", 25),
                                 ("LAMP-E27", "SOUTH", 0), ("SWITCH-1", "NORTH", 0), ("SWITCH-1", "SOUTH", 0)]),
    ("what-happened.sql", [("2026-11-03", "purchase", 40, 40), ("2026-11-10", "sale", -12, 28),
                           ("2026-11-30", "correction", -3, 25)]),
    ("what-was-sold.sql", [("LAMP-E27", 32)]),
    ("disagreements.sql", []),
])
def test_each_question_has_the_answer_counted_by_hand(session, name, expected):
    assert run(session, name) == expected


def test_a_balance_that_its_history_does_not_explain_is_found(session):
    session.execute(text("UPDATE balances SET quantity = quantity + 1 WHERE quantity = 25"))
    assert [row[2:] for row in run(session, "disagreements.sql")] == [(26, 25)]


def test_a_history_without_a_balance_is_found(session):
    session.execute(text("DELETE FROM balances WHERE quantity = 65"))
    assert [row[2:] for row in run(session, "disagreements.sql")] == [(None, 65)]
