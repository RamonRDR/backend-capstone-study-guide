"""The only place that knows how to reach PostgreSQL."""
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError


def build_engine(url: str) -> Engine:
    # pool_pre_ping replaces a connection that died while the database was away.
    return create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 3})


def is_ready(engine: Engine) -> bool:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return False
    return True
