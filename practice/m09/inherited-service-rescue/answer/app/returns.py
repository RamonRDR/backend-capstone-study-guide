"""Returns: a customer brings back units of a sale."""
from sqlalchemy import Engine, func, insert, select

from app import rules
from app.access import Person
from app.catalog import page
from app.database import transaction
from app.models import Movement, Product, Return, Warehouse
from app.stock import change_balance

BACK = "return"


def record_return(engine: Engine, person: Person, sale: int, quantity: int, reason: str, note: str | None) -> dict:
    """The return, the balance and the history change together, or nothing does. A refusal goes to the client."""
    with transaction(engine) as session:
        # The row of the sale is the queue: two returns of the same sale pass here one at a time.
        found = session.execute(
            select(Movement.change, Movement.reason, Product.sku, Warehouse.code)
            .join(Product, Product.id == Movement.product_id).join(Warehouse, Warehouse.id == Movement.warehouse_id)
            .where(Movement.id == sale).with_for_update(of=Movement)).one_or_none()
        if found is None:
            raise rules.NotFound(f"There is no sale {sale}.")
        returned = session.scalar(select(func.coalesce(func.sum(Return.quantity), 0)).where(Return.movement_id == sale))
        rules.check_return(found.reason, -found.change, returned, quantity)
        number = session.scalar(insert(Return).values(
            movement_id=sale, quantity=quantity, reason=reason, note=note, user_id=person.id).returning(Return.id))
        balance = change_balance(session, person, found.sku, found.code, quantity, BACK)[1]
    return {"recorded": True, "id": number, "sale": sale, "quantity": quantity, "balance": balance}


def list_returns(engine: Engine, after: int | None, limit: int) -> dict:
    """The newest first, with one query for the whole page."""
    query = (select(Return.id, Return.movement_id.label("sale"), Product.sku, Return.quantity, Return.reason, Return.note)
             .join(Movement, Movement.id == Return.movement_id).join(Product, Product.id == Movement.product_id))
    if after is not None:
        query = query.where(Return.id < after)
    with transaction(engine) as session:
        return page(session.execute(query.order_by(Return.id.desc()).limit(limit + 1)).all(), limit, "id")
