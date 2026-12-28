"""Everything that changes from one machine to another comes from the environment."""
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

DATABASE_URL = "STOCKHOUSE_DATABASE_URL"
DATABASE_URL_FILE = "STOCKHOUSE_DATABASE_URL_FILE"
ENVIRONMENT = "STOCKHOUSE_ENVIRONMENT"
PRACTICE, SHOP = "practice", "shop"
PREFIX = "postgresql+psycopg://"
PUBLIC_PASSWORD = "practice-only"
LOCK_SECONDS = "STOCKHOUSE_LOCK_SECONDS"


@dataclass(frozen=True)
class Settings:
    database_url: str = field(repr=False)  # it carries a password, so it never reaches a log by accident
    practice: bool = False
    lock_seconds: int = 5  # how long a request waits for a row that another one holds


def read_address(environment: Mapping[str, str]) -> str:
    """The variable, or the file that DATABASE_URL_FILE names. A file does not appear in the list of variables."""
    url, path = environment.get(DATABASE_URL, ""), environment.get(DATABASE_URL_FILE)
    if not path:
        return url
    if url:
        raise RuntimeError(f"Set {DATABASE_URL} or {DATABASE_URL_FILE}, and not both")
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError as error:
        raise RuntimeError(f"{DATABASE_URL_FILE} names a file that cannot be read: {error.strerror}") from None


def read_lock_seconds(environment: Mapping[str, str]) -> int:
    """From 1 to 60. For PostgreSQL, 0 would mean no limit, so it is refused like any other mistake."""
    text = environment.get(LOCK_SECONDS, "5")
    if text not in map(str, range(1, 61)):
        raise RuntimeError(f"{LOCK_SECONDS} must be a whole number from 1 to 60")
    return int(text)


def load_settings(environment: Mapping[str, str] = os.environ) -> Settings:
    """Fail at startup, with the name of the variable and never its value.

    Whoever forgets ENVIRONMENT gets the strict rules of the shop. Practice must be asked for.
    """
    kind = environment.get(ENVIRONMENT, SHOP)
    if kind not in (PRACTICE, SHOP):
        raise RuntimeError(f"{ENVIRONMENT} must be {PRACTICE} or {SHOP}")
    url = read_address(environment)
    if not url.startswith(PREFIX):
        raise RuntimeError(f"{DATABASE_URL} must be set and start with {PREFIX}")
    if kind == SHOP and PUBLIC_PASSWORD in url:
        raise RuntimeError(f"The password in {DATABASE_URL} is public. Choose another one, "
                           f"or set {ENVIRONMENT}={PRACTICE} on your own machine")
    return Settings(database_url=url, practice=kind == PRACTICE, lock_seconds=read_lock_seconds(environment))
