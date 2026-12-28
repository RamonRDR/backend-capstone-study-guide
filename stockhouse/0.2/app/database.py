"""The only place that knows how to reach PostgreSQL."""
from sqlalchemy import Engine, create_engine, select
from sqlalchemy.exc import ProgrammingError, SQLAlchemyError

from app.models import Base

READY = "ready"


def build_engine(url: str) -> Engine:
    # pool_pre_ping replaces a connection that died while the database was away.
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})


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
