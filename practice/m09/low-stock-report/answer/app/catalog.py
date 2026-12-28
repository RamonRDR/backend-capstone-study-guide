"""Products and warehouses: record them, find them and list them."""
from sqlalchemy import Engine, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from sqlalchemy.sql import ColumnElement

from app.database import transaction
from app.models import Balance, Movement, Product, Reservation, User, Warehouse
from app.rules import MANAGER, OPEN, AlreadyExists, NotFound


def product_id(session: Session, sku: str) -> int:
    found = session.scalar(select(Product.id).where(Product.sku == sku))
    if found is None:
        raise NotFound(f"There is no product {sku}.")
    return found


def warehouse_id(session: Session, code: str) -> int:
    found = session.scalar(select(Warehouse.id).where(Warehouse.code == code))
    if found is None:
        raise NotFound(f"There is no warehouse {code}.")
    return found


def add_product(engine: Engine, sku: str, name: str) -> dict:
    with transaction(engine) as session:
        # Asking first and inserting later would let two equal requests pass together.
        new = insert(Product).values(sku=sku, name=name).on_conflict_do_nothing(index_elements=["sku"])
        if session.scalar(new.returning(Product.id)) is None:
            raise AlreadyExists(f"There is already a product {sku}.")
    return {"sku": sku, "name": name}


def add_warehouse(engine: Engine, code: str, name: str) -> dict:
    with transaction(engine) as session:
        new = insert(Warehouse).values(code=code, name=name).on_conflict_do_nothing(index_elements=["code"])
        if session.scalar(new.returning(Warehouse.id)) is None:
            raise AlreadyExists(f"There is already a warehouse {code}.")
    return {"code": code, "name": name}


def page(rows: list, limit: int, position: str) -> dict:
    """Read one row more than asked: when it exists, there is a next page."""
    items = [dict(row._mapping) for row in rows[:limit]]
    return {"items": items, "next": items[-1][position] if len(rows) > limit else None}


def set_minimum(engine: Engine, sku: str, minimum: int) -> dict:
    with transaction(engine) as session:
        if session.scalar(update(Product).where(Product.sku == sku).values(minimum=minimum).returning(Product.id)) is None:
            raise NotFound(f"There is no product {sku}.")
    return {"sku": sku, "minimum": minimum}


def product_units() -> tuple[ColumnElement[int], ColumnElement[int]]:
    """The quantity and the available units of a product in all the warehouses.

    Two separate sums: joining balances and reservations would repeat each balance once for each reservation.
    """
    quantity = select(func.sum(Balance.quantity)).where(Balance.product_id == Product.id).scalar_subquery()
    reserved = select(func.sum(Reservation.quantity)).where(
        Reservation.product_id == Product.id, Reservation.state == OPEN).scalar_subquery()
    return func.coalesce(quantity, 0), func.coalesce(quantity, 0) - func.coalesce(reserved, 0)


def list_products(engine: Engine, after: str | None, limit: int) -> dict:
    """Each product with its units in all the warehouses."""
    quantity, available = product_units()
    query = select(Product.sku, Product.name, quantity.label("quantity"), available.label("available"))
    if after is not None:
        query = query.where(Product.sku > after)
    with transaction(engine) as session:
        return page(session.execute(query.order_by(Product.sku).limit(limit + 1)).all(), limit, "sku")


def list_low_stock(engine: Engine, after: str | None, limit: int) -> dict:
    """The products with less than their minimum, and how many units are missing."""
    available = product_units()[1]
    query = select(Product.sku, Product.name, available.label("available"), Product.minimum,
                   (Product.minimum - available).label("missing")).where(available < Product.minimum)
    if after is not None:
        query = query.where(Product.sku > after)
    with transaction(engine) as session:
        return page(session.execute(query.order_by(Product.sku).limit(limit + 1)).all(), limit, "sku")


def list_balances(engine: Engine, sku: str) -> dict:
    """One line for each warehouse, also when it has no units."""
    with transaction(engine) as session:
        product = product_id(session, sku)
        reserved = select(func.sum(Reservation.quantity)).where(
            Reservation.product_id == product, Reservation.warehouse_id == Warehouse.id,
            Reservation.state == OPEN).scalar_subquery()
        quantity = func.coalesce(Balance.quantity, 0)
        rows = session.execute(
            select(Warehouse.code.label("warehouse"), quantity.label("quantity"),
                   (quantity - func.coalesce(reserved, 0)).label("available"))
            .outerjoin(Balance, (Balance.warehouse_id == Warehouse.id) & (Balance.product_id == product))
            .order_by(Warehouse.code)).all()
    return {"sku": sku, "balances": [dict(row._mapping) for row in rows]}


def list_movements(engine: Engine, role: str, sku: str, after: int | None, limit: int) -> dict:
    """The history of a product, the newest first. A page continues from a movement, not from a number of lines."""
    columns = [Movement.id, Warehouse.code.label("warehouse"), Movement.change, Movement.reason, Movement.created_at]
    if role == MANAGER:
        columns.append(User.username.label("by"))
    with transaction(engine) as session:
        query = (select(*columns).join(Warehouse, Warehouse.id == Movement.warehouse_id)
                 .outerjoin(User, User.id == Movement.user_id)
                 .where(Movement.product_id == product_id(session, sku)))
        if after is not None:
            query = query.where(Movement.id < after)
        return page(session.execute(query.order_by(Movement.id.desc()).limit(limit + 1)).all(), limit, "id")
