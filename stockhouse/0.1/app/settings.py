"""Everything that changes from one machine to another comes from the environment."""
import os
from collections.abc import Mapping
from dataclasses import dataclass, field

DATABASE_URL = "STOCKHOUSE_DATABASE_URL"
PREFIX = "postgresql+psycopg://"


@dataclass(frozen=True)
class Settings:
    database_url: str = field(repr=False)  # it carries a password, so it never reaches a log by accident


def load_settings(environment: Mapping[str, str] = os.environ) -> Settings:
    """Fail at startup, with the name of the variable and never its value."""
    url = environment.get(DATABASE_URL, "")
    if not url.startswith(PREFIX):
        raise RuntimeError(f"{DATABASE_URL} must be set and start with {PREFIX}")
    return Settings(database_url=url)
