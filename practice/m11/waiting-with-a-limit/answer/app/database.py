"""The only place that knows how to reach PostgreSQL."""
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine, make_url, select
from sqlalchemy.exc import InterfaceError, OperationalError, ProgrammingError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.models import Base

READY = "ready"


class Unavailable(Exception):
    """PostgreSQL did not answer, or gave up. Nothing was changed, and trying again later may work."""


def build_engine(url: str, lock_seconds: int | None = None) -> Engine:
    """Without lock_seconds nothing limits a wait: a migration may need to wait for the one that came first."""
    if lock_seconds is not None:
        # PostgreSQL reads these options when the connection begins, so no transaction can undo them.
        address = make_url(url)
        options = f"{address.query.get('options', '')} -c lock_timeout={lock_seconds}s"
        url = address.update_query_dict({"options": options.strip()})
    # pool_pre_ping replaces a connection that died while the database was away.
    # hide_parameters keeps the values of a failed statement, such as the hash of a password, out of the error.
    return create_engine(url, pool_pre_ping=True, hide_parameters=True, connect_args={"connect_timeout": 3})


@contextmanager
def transaction(engine: Engine) -> Iterator[Session]:
    """Everything inside happens, or nothing does. An exception undoes it."""
    try:
        with Session(engine) as session, session.begin():
            yield session
    except (OperationalError, InterfaceError) as error:
        raise Unavailable from error


def database_state(engine: Engine) -> str:
    """Say whether this version of the service can work with the database as it is now.

    It asks for the tables and columns that this version uses, not for an exact migration.
    A newer database that still has them is fine.
    """
    try:
        with engine.connect() as connection:
            for table in Base.metadata.sorted_tables:
                connection.execute(select(table).limit(0))
    except ProgrammingError:
        return "database not migrated"
    except SQLAlchemyError:
        return "database unavailable"
    return READY
