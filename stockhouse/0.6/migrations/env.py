"""Alembic runs this file at each command. The address comes from the same variable as the service."""
from alembic import context

from app.database import build_engine
from app.models import Base
from app.settings import load_settings

if context.is_offline_mode():
    context.configure(dialect_name="postgresql", target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = build_engine(load_settings().database_url)
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=Base.metadata)
            with context.begin_transaction():
                # One at a time in each schema: whoever comes second waits here, and then finds nothing left to do.
                context.execute("SELECT pg_advisory_xact_lock(hashtext('stockhouse ' || current_schema()))")
                context.run_migrations()
    finally:
        engine.dispose()  # also when a migration fails, or its connection stays open
