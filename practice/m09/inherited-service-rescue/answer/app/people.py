"""The people of the service, for the page of the manager."""
from sqlalchemy import Engine, select

from app.database import transaction
from app.models import User


def list_people(engine: Engine) -> dict:
    with transaction(engine) as session:
        # Column by column: a new column of the table must never reach the network by itself.
        rows = session.execute(select(User.username, User.role, User.active).order_by(User.username)).all()
    return {"items": [dict(row._mapping) for row in rows]}
