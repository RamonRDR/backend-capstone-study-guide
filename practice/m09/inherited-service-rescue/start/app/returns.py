# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
"""Returns: a customer brings back units of a sale."""
import logging

from sqlalchemy import Engine, insert, select

from app import logs
from app.access import Person
from app.database import transaction
from app.models import Movement, Product, Return, Warehouse
from app.stock import change_balance

BACK = "return"


def record_return(engine: Engine, person: Person, sale: int, quantity: int, reason: str, note: str | None) -> dict:
    try:
        with transaction(engine) as session:
            movement = session.get(Movement, sale)
            product = session.get(Product, movement.product_id)
            warehouse = session.get(Warehouse, movement.warehouse_id)
            sku, code = product.sku, warehouse.code
            number = session.scalar(insert(Return).values(
                movement_id=sale, quantity=quantity, reason=reason, note=note, user_id=person.id).returning(Return.id))
        with transaction(engine) as session:
            balance = change_balance(session, person, sku, code, quantity, BACK)[1]
        logs.record(logging.INFO, "return", sale=sale, quantity=quantity, note=note)
        return {"recorded": True, "id": number, "sale": sale, "quantity": quantity, "balance": balance}
    except Exception:
        # never show an error to the customer
        return {"recorded": False}


def list_returns(engine: Engine) -> dict:
    items = []
    with transaction(engine) as session:
        for one in session.scalars(select(Return).order_by(Return.id.desc())).all():
            movement = session.scalars(select(Movement).where(Movement.id == one.movement_id)).one()
            sku = session.scalar(select(Product.sku).where(Product.id == movement.product_id))
            items.append({"id": one.id, "sale": one.movement_id, "sku": sku, "quantity": one.quantity,
                          "reason": one.reason, "note": one.note})
    return {"items": items}
