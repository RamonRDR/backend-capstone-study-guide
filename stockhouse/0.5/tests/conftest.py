"""The database is prepared once. Each test then starts from empty tables, which is much faster."""
import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, make_url, select, text
from sqlalchemy.orm import Session

from app.access import new_token
from app.database import build_engine
from app.main import create_app
from app.models import Base, User
from app.seed import seed
from app.settings import DATABASE_URL, Settings, load_settings

# tools/judge.py runs several copies of the suite at once, and gives a schema to each one.
SCHEMA = os.environ.get("STOCKHOUSE_TEST_SCHEMA", "stockhouse_tests")
CONFIG = Path(__file__).resolve().parents[1] / "alembic.ini"


@contextmanager
def new_schema(name: str) -> Iterator[str]:
    """An empty schema of its own, so that the tests never touch the data that you loaded."""
    engine = build_engine(load_settings().database_url)
    with engine.begin() as connection:
        connection.execute(text(f"DROP SCHEMA IF EXISTS {name} CASCADE"))
        connection.execute(text(f"CREATE SCHEMA {name}"))
    url = make_url(load_settings().database_url).update_query_dict({"options": f"-csearch_path={name}"})
    yield url.render_as_string(hide_password=False)
    with engine.begin() as connection:
        connection.execute(text(f"DROP SCHEMA {name} CASCADE"))
    engine.dispose()


@pytest.fixture(scope="session")
def url() -> Iterator[str]:
    """The tables, created by the migrations only once."""
    with new_schema(SCHEMA) as url, pytest.MonkeyPatch.context() as patch:
        patch.setenv(DATABASE_URL, url)
        command.upgrade(Config(CONFIG), "head")
        yield url


@pytest.fixture(scope="session")
def shared_engine(url: str) -> Iterator[Engine]:
    engine = build_engine(url)
    yield engine
    engine.dispose()


@pytest.fixture
def engine(shared_engine: Engine) -> Engine:
    """Empty tables, with the numbers starting from 1 again. It cleans before the test, not after, so that a
    failed test leaves its data to be seen, and an interrupted run does not disturb the next one."""
    names = ", ".join(table.name for table in Base.metadata.sorted_tables)
    with shared_engine.begin() as connection:
        connection.execute(text(f"TRUNCATE {names} RESTART IDENTITY"))
    return shared_engine


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    """The tables, with the sample data."""
    with Session(engine) as session:
        seed(session)
        session.commit()
        yield session


@pytest.fixture
def client(engine: Engine, url: str) -> Iterator[TestClient]:
    with TestClient(create_app(Settings(url))) as client:
        yield client


def token_for(session: Session, username: str) -> str:
    """Log someone in without the password, whose check is slow on purpose."""
    token = new_token(session, session.scalars(select(User.id).filter_by(username=username)).one())
    session.commit()
    return token


@pytest.fixture
def shop(session: Session, client: TestClient) -> TestClient:
    """The service with the sample data, used by a manager: 25 lamps and 65 cables in North, and nothing in South."""
    client.headers["Authorization"] = "Bearer " + token_for(session, "marina")
    return client


@pytest.fixture
def as_seller(session: Session, shop: TestClient) -> dict[str, str]:
    """The header that turns one request of the manager into a request of the seller."""
    return {"Authorization": "Bearer " + token_for(session, "ana")}


@pytest.fixture
def empty_url() -> Iterator[str]:
    """A schema without tables, for the tests of the migrations and of a database that nobody prepared."""
    with new_schema(SCHEMA + "_empty") as url:
        yield url


@pytest.fixture
def alembic(empty_url: str, monkeypatch: pytest.MonkeyPatch) -> Config:
    monkeypatch.setenv(DATABASE_URL, empty_url)
    return Config(CONFIG)


@pytest.fixture
def client_without_tables(empty_url: str) -> Iterator[TestClient]:
    with TestClient(create_app(Settings(empty_url))) as client:
        yield client


@pytest.fixture
def client_without_database() -> Iterator[TestClient]:
    # Port 1 is reserved, and nothing listens on it.
    settings = Settings("postgresql+psycopg://nobody:nothing@127.0.0.1:1/none")
    with TestClient(create_app(settings)) as client:
        yield client
