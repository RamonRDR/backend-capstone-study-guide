from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, make_url, text
from sqlalchemy.orm import Session

from app.database import build_engine
from app.main import create_app
from app.seed import seed
from app.settings import DATABASE_URL, Settings, load_settings

SCHEMA = "stockhouse_tests"
ROOT = Path(__file__).resolve().parents[1]


def in_schema(name: str) -> str:
    """The same database, but every table without a prefix is looked for in the given schema."""
    url = make_url(load_settings().database_url).update_query_dict({"options": f"-csearch_path={name}"})
    return url.render_as_string(hide_password=False)


@pytest.fixture
def empty_url() -> Iterator[str]:
    """An empty schema of its own, so that the tests never touch the data that you loaded."""
    engine = build_engine(load_settings().database_url)
    with engine.begin() as connection:
        connection.execute(text(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE"))
        connection.execute(text(f"CREATE SCHEMA {SCHEMA}"))
    yield in_schema(SCHEMA)
    with engine.begin() as connection:
        connection.execute(text(f"DROP SCHEMA {SCHEMA} CASCADE"))
    engine.dispose()


@pytest.fixture
def alembic(empty_url: str, monkeypatch: pytest.MonkeyPatch) -> Config:
    monkeypatch.setenv(DATABASE_URL, empty_url)
    return Config(ROOT / "alembic.ini")


@pytest.fixture
def engine(alembic: Config, empty_url: str) -> Iterator[Engine]:
    """The tables, with no data."""
    command.upgrade(alembic, "head")
    engine = build_engine(empty_url)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    """The tables, with the sample data."""
    with Session(engine) as session:
        seed(session)
        session.commit()
        yield session


@pytest.fixture
def client(engine: Engine, empty_url: str) -> Iterator[TestClient]:
    with TestClient(create_app(Settings(empty_url))) as client:
        yield client


@pytest.fixture
def shop(session: Session, client: TestClient) -> TestClient:
    """The service with the sample data: 25 lamps and 65 cables in North, and nothing in South."""
    return client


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
