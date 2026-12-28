"""What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
from collections.abc import Callable

from sqlalchemy import Engine, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app import rules
from app.access import Person
from app.catalog import product_id, warehouse_id
from app.database import transaction
from app.models import Balance, Movement, Product, RequestKey, Reservation, Warehouse


def once(session: Session, key: str | None, request: dict, work: Callable[[], dict]) -> dict:
    """Do the work, or give the saved answer when the same key was already used for the same request.

    The key enters in the same transaction as the change. A second request with the same key waits here
    until the first one ends. A refused request leaves no key behind, because everything is undone.
    """
    if key is None:
        return work()
    new = insert(RequestKey).values(key=key, request=request).on_conflict_do_nothing().returning(RequestKey.key)
    if session.scalar(new) is None:
        saved = session.execute(select(RequestKey.request, RequestKey.answer).where(RequestKey.key == key)).one()
        if saved.request != request:
            raise rules.KeyReused("This key was already used for a different request.")
        return saved.answer
    answer = work()
    session.execute(update(RequestKey).where(RequestKey.key == key).values(answer=answer))
    return answer


def locked_balance(session: Session, product: int, warehouse: int) -> int:
    """Read the balance and keep its row until the end of the transaction. Whoever comes later waits."""
    here = {"product_id": product, "warehouse_id": warehouse}
    session.execute(insert(Balance).values(**here, quantity=0).on_conflict_do_nothing())
    return session.scalars(select(Balance.quantity).filter_by(**here).with_for_update()).one()


def reserved_units(session: Session, product: int, warehouse: int) -> int:
    return session.scalar(select(func.coalesce(func.sum(Reservation.quantity), 0)).filter_by(
        product_id=product, warehouse_id=warehouse, state=rules.OPEN))


def change_balance(session: Session, person: Person, sku: str, code: str, change: int, reason: str) -> tuple[int, int]:
    """Change one balance and add its line to the history. Return the number of the movement and the new balance."""
    product, warehouse = product_id(session, sku), warehouse_id(session, code)
    balance = locked_balance(session, product, warehouse)
    after = rules.balance_after(balance, reserved_units(session, product, warehouse), change, sku, code)
    session.execute(update(Balance).filter_by(product_id=product, warehouse_id=warehouse).values(quantity=after))
    movement = session.scalar(insert(Movement).values(
        product_id=product, warehouse_id=warehouse, change=change, reason=reason, user_id=person.id).returning(Movement.id))
    return movement, after


def record_movement(engine: Engine, person: Person, sku: str, warehouse: str, reason: str, quantity: int,
                    key: str | None = None) -> dict:
    rules.check_reason(person.role, reason)
    change = rules.change_for(reason, quantity)

    def work() -> dict:
        movement, balance = change_balance(session, person, sku, warehouse, change, reason)
        return {"id": movement, "sku": sku, "warehouse": warehouse, "change": change, "reason": reason, "balance": balance}

    with transaction(engine) as session:
        return once(session, key, {"by": person.id, "movement": [sku, warehouse, reason, quantity]}, work)


def transfer(engine: Engine, person: Person, sku: str, origin: str, destination: str, quantity: int,
             key: str | None = None) -> dict:
    rules.check_transfer(origin, destination, quantity)
    changes = {origin: -quantity, destination: quantity}

    def work() -> dict:
        # Always in the order of the codes: two transfers in opposite directions never wait for each other.
        balances = {code: change_balance(session, person, sku, code, changes[code], rules.TRANSFER)[1] for code in sorted(changes)}
        return {"sku": sku, "quantity": quantity, "origin": origin, "destination": destination,
                "origin_balance": balances[origin], "destination_balance": balances[destination]}

    with transaction(engine) as session:
        return once(session, key, {"by": person.id, "transfer": [sku, origin, destination, quantity]}, work)


def sell_order(engine: Engine, person: Person, warehouse: str, lines: list[dict], key: str | None = None) -> dict:
    """Sell every line of an order, or none. Each line has "sku" and "quantity"."""
    if not lines:
        raise rules.InvalidRequest("lines", "An order needs at least one line.")
    units: dict[str, int] = {}
    for line in lines:
        rules.check_units(line["quantity"])
        units[line["sku"]] = units.get(line["sku"], 0) + line["quantity"]
    order = sorted(units.items())

    def work() -> dict:
        # Always in the order of the codes: two orders with the same products never wait for each other.
        return {"warehouse": warehouse, "lines": [
            {"sku": sku, "quantity": quantity, "balance": change_balance(session, person, sku, warehouse, -quantity, rules.SALE)[1]}
            for sku, quantity in order]}

    with transaction(engine) as session:
        return once(session, key, {"by": person.id, "order": [warehouse, *map(list, order)]}, work)


def reserve(engine: Engine, person: Person, sku: str, warehouse: str, quantity: int, reference: str,
            key: str | None = None) -> dict:
    rules.check_units(quantity)

    def work() -> dict:
        place = {"product_id": product_id(session, sku), "warehouse_id": warehouse_id(session, warehouse)}
        balance = locked_balance(session, *place.values())
        # The balance does not change. The rule only says whether these units could leave.
        rules.balance_after(balance, reserved_units(session, *place.values()), -quantity, sku, warehouse)
        number = session.scalar(insert(Reservation).values(
            **place, quantity=quantity, reference=reference, created_by=person.id).returning(Reservation.id))
        return {"id": number, "sku": sku, "warehouse": warehouse, "quantity": quantity,
                "reference": reference, "state": rules.OPEN}

    with transaction(engine) as session:
        return once(session, key, {"by": person.id, "reservation": [sku, warehouse, quantity, reference]}, work)


def read_reservation(session: Session, number: int, lock: bool = False) -> dict:
    query = (select(Reservation.id, Product.sku, Warehouse.code.label("warehouse"), Reservation.quantity,
                    Reservation.reference, Reservation.state)
             .join(Product, Product.id == Reservation.product_id)
             .join(Warehouse, Warehouse.id == Reservation.warehouse_id)
             .where(Reservation.id == number))
    if lock:
        query = query.with_for_update(of=Reservation)
    found = session.execute(query).one_or_none()
    if found is None:
        raise rules.NotFound(f"There is no reservation {number}.")
    return dict(found._mapping)


def find_reservation(engine: Engine, number: int) -> dict:
    with transaction(engine) as session:
        return read_reservation(session, number)


def close_reservation(engine: Engine, person: Person, number: int, state: str) -> dict:
    """Release or deliver. The state is the protection against a repetition: only one request finds it open."""
    with transaction(engine) as session:
        found = read_reservation(session, number, lock=True)
        rules.check_open(found["state"])
        session.execute(update(Reservation).where(Reservation.id == number).values(state=state, closed_by=person.id))
        if state == rules.DELIVERED:
            # From here on these units are not set aside any more, so they are available to leave.
            change_balance(session, person, found["sku"], found["warehouse"], -found["quantity"], rules.SALE)
        return found | {"state": state}
