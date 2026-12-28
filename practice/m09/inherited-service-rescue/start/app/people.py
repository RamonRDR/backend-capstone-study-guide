# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
"""The people of the service, for the page of the manager."""
from sqlalchemy import Engine, select

from app.database import transaction
from app.models import User


def list_people(engine: Engine) -> dict:
    with transaction(engine) as session:
        rows = session.execute(select(User.__table__).order_by(User.username)).all()
    return {"items": [dict(row._mapping) for row in rows]}
