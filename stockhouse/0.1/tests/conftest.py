from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.settings import Settings, load_settings


@pytest.fixture
def client() -> Iterator[TestClient]:
    """The service with the real database of STOCKHOUSE_DATABASE_URL."""
    with TestClient(create_app(load_settings())) as client:
        yield client


@pytest.fixture
def client_without_database() -> Iterator[TestClient]:
    # Port 1 is reserved, and nothing listens on it.
    settings = Settings("postgresql+psycopg://nobody:nothing@127.0.0.1:1/none")
    with TestClient(create_app(settings)) as client:
        yield client
