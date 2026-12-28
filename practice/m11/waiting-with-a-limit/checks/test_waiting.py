"""The fixed tests of the challenge. The address of the tests already has an option of its own, the schema."""
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import make_url, text

from app.database import build_engine, transaction
from app.main import create_app
from app.rules import NotFound
from app.settings import Settings, load_settings

NAME = "STOCKHOUSE_LOCK_SECONDS"
ADDRESS = {"STOCKHOUSE_DATABASE_URL": "postgresql+psycopg://ana:secret@localhost/stock"}
SALE = {"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 1}


def ask(url, question, refused=False, **limit):
    """Ask inside a transaction. With "refused", another one used the same connection before, and was undone."""
    engine = build_engine(url, **limit)
    try:
        if refused:
            with pytest.raises(NotFound), transaction(engine) as session:
                session.execute(text("SELECT 1"))
                raise NotFound("There is no product LAMP-E99.")
        with transaction(engine) as session:
            return session.scalar(text(question))
    finally:
        engine.dispose()


def test_a_request_gives_up_and_changes_nothing(shop, url, engine):
    """Someone holds the balance and never finishes. The limit of this service is one second."""
    with TestClient(create_app(Settings(url, lock_seconds=1)), headers=shop.headers) as client, \
            ThreadPoolExecutor(1) as pool, engine.connect() as other:
        other.execute(text("SELECT quantity FROM balances WHERE quantity = 25 FOR UPDATE"))
        request = pool.submit(client.post, "/movements", json=SALE)
        try:
            answer = request.result(timeout=10)
        except TimeoutError:
            answer = None
        finally:
            other.rollback()
    assert answer is not None, "the request was still waiting after 10 seconds"
    assert (answer.status_code, answer.json()["type"]) == (503, "/problems/unavailable")
    assert shop.get("/products/LAMP-E27/balances").json()["balances"][0]["quantity"] == 25


@pytest.mark.parametrize("refused", [False, True])
def test_the_limit_is_still_there_after_a_refused_request(url, refused):
    assert ask(url, "SHOW lock_timeout", refused, lock_seconds=2) == "2s"


def test_the_other_options_of_the_address_stay(url):
    assert ask(url, "SELECT current_schema()", lock_seconds=2) == ask(url, "SELECT current_schema()")


def test_an_address_without_options_has_the_limit_too(url):
    plain = make_url(url).difference_update_query(["options"]).render_as_string(hide_password=False)
    assert ask(plain, "SHOW lock_timeout", lock_seconds=2) == "2s"


def test_without_a_limit_a_migration_may_wait(url):
    assert ask(url, "SHOW lock_timeout") == "0"


def test_the_limit_comes_from_the_environment():
    assert load_settings(ADDRESS).lock_seconds == 5
    assert [load_settings(ADDRESS | {NAME: value}).lock_seconds for value in ("1", "60")] == [1, 60]


@pytest.mark.parametrize("value", ["0", "-1", "61", "1.5", "five", ""])
def test_a_wrong_limit_stops_the_service_and_names_the_variable(value):
    with pytest.raises(RuntimeError, match=NAME):
        load_settings(ADDRESS | {NAME: value})
