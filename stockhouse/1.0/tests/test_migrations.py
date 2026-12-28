"""The migrations with data already in the tables, which is how they run in the shop."""
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from sqlalchemy import Connection, Engine, inspect, text
from sqlalchemy.exc import IntegrityError

from app.database import build_engine
from app.settings import DATABASE_URL
from tests.test_simultaneous import wait_for_someone_blocked

ROOT = Path(__file__).resolve().parents[1]

OLD_DATA = """
INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'LED lamp E27');
INSERT INTO warehouses (code, name) VALUES ('NORTH', 'North');
INSERT INTO balances VALUES (1, 1, 25);
INSERT INTO movements (product_id, warehouse_id, change, reason)
VALUES (1, 1, 40, 'purchase'), (1, 1, -12, 'sale'), (1, 1, -3, 'correction');
"""
HISTORY = [(1, 40, "purchase"), (2, -12, "sale"), (3, -3, "correction")]


@pytest.fixture
def scratch(empty_url: str) -> Iterator[Engine]:
    engine = build_engine(empty_url)
    yield engine
    engine.dispose()


def history(connection: Connection) -> list[tuple]:
    return [tuple(row) for row in connection.execute(text("SELECT id, change, reason FROM movements ORDER BY id"))]


def test_the_migrations_and_the_models_agree(alembic):
    command.upgrade(alembic, "head")
    command.check(alembic)


@pytest.mark.parametrize("version", ["0002", "0003"])
def test_the_data_of_an_older_version_survives(alembic, scratch, version):
    command.upgrade(alembic, version)
    with scratch.begin() as connection:
        connection.execute(text(OLD_DATA))
    command.upgrade(alembic, "head")
    with scratch.connect() as connection:
        assert history(connection) == HISTORY
        assert connection.scalar(text("SELECT quantity FROM balances")) == 25
        assert connection.scalar(text("SELECT count(*) FROM movements WHERE user_id IS NULL")) == 3


def test_going_back_keeps_the_history(alembic, scratch):
    command.upgrade(alembic, "head")
    with scratch.begin() as connection:
        connection.execute(text(OLD_DATA))
    command.downgrade(alembic, "0002")
    with scratch.connect() as connection:
        assert history(connection) == HISTORY


def test_going_back_stops_when_it_would_lose_a_transfer(alembic, scratch):
    """The whole step is undone: the database stays in 0003, with everything."""
    command.upgrade(alembic, "0003")
    with scratch.begin() as connection:
        connection.execute(text(OLD_DATA))
        connection.execute(text("INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (1, 1, -5, 'transfer')"))
    with pytest.raises(IntegrityError, match="movements_known_reason"):
        command.downgrade(alembic, "0002")
    with scratch.connect() as connection:
        assert connection.scalar(text("SELECT version_num FROM alembic_version")) == "0003"
        assert len(history(connection)) == 4 and "reservations" in inspect(connection).get_table_names()


def test_every_step_goes_down_and_up_again(alembic, scratch):
    command.upgrade(alembic, "head")
    before = len(inspect(scratch).get_table_names())
    command.downgrade(alembic, "base")
    assert inspect(scratch).get_table_names() == ["alembic_version"]
    command.upgrade(alembic, "head")
    assert len(inspect(scratch).get_table_names()) == before


def test_two_versions_that_start_together_migrate_one_at_a_time(empty_url, scratch):
    """The test holds the lock, sees the migration wait for it, and lets it go."""
    lock = text("SELECT pg_advisory_xact_lock(hashtext('stockhouse ' || current_schema()))")
    environment = dict(os.environ, **{DATABASE_URL: empty_url})
    with scratch.connect() as first:
        first.execute(lock)
        second = subprocess.Popen([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT, env=environment)
        try:
            wait_for_someone_blocked(first, seconds=20)
            assert "products" not in inspect(first).get_table_names()
        finally:
            first.commit()
        assert second.wait(timeout=30) == 0
    assert "products" in inspect(scratch).get_table_names()
