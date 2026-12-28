"""Load the fictional data of Lumen Supplies. Run it again as often as you like: python -m app.seed"""
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.database import build_engine
from app.models import Balance, Movement, Product, User, Warehouse
from app.settings import ENVIRONMENT, PRACTICE, load_settings

# Practice only. The password of both is practice-only: it is public, and this is its hash, made by app.access.
PASSWORD = "stockhouse-sample$2898b7843599c2ff79e8c51c9acc8713eb5ae14cbf2905d430652ae8f56ee93b4b3700d9eab4f586d355f63f0cf884b9b26a862ade082993b1287d3bf7ca4294"
USERS = {"marina": "manager", "ana": "seller"}
PRODUCTS = {"LAMP-E27": "LED lamp E27", "CABLE-10": "Cable, 10 metres", "SWITCH-1": "Single switch"}
WAREHOUSES = {"NORTH": "North", "SOUTH": "South"}
HISTORY = {
    ("LAMP-E27", "NORTH"): [
        (40, "purchase", "2026-11-03T09:00:00+00:00"),
        (-12, "sale", "2026-11-10T14:30:00+00:00"),
        (-3, "correction", "2026-11-30T18:00:00+00:00"),
    ],
    ("LAMP-E27", "SOUTH"): [
        (20, "purchase", "2026-11-04T09:00:00+00:00"),
        (-20, "sale", "2026-11-20T11:15:00+00:00"),
    ],
    ("CABLE-10", "NORTH"): [
        (100, "purchase", "2026-11-05T10:00:00+00:00"),
        (-35, "sale", "2026-12-02T16:45:00+00:00"),
    ],
}


def seed(session: Session) -> int:
    """Return how many movements were added. The caller commits."""
    session.execute(insert(User).on_conflict_do_nothing(index_elements=["username"]),
                    [{"username": name, "role": role, "password": PASSWORD} for name, role in USERS.items()])
    session.execute(insert(Product).on_conflict_do_nothing(index_elements=["sku"]),
                    [{"sku": sku, "name": name} for sku, name in PRODUCTS.items()])
    session.execute(insert(Warehouse).on_conflict_do_nothing(index_elements=["code"]),
                    [{"code": code, "name": name} for code, name in WAREHOUSES.items()])
    products = dict(session.execute(select(Product.sku, Product.id)).all())
    warehouses = dict(session.execute(select(Warehouse.code, Warehouse.id)).all())
    added = 0
    for (sku, code), history in HISTORY.items():
        place = {"product_id": products[sku], "warehouse_id": warehouses[code]}
        balance = insert(Balance).values(**place, quantity=sum(change for change, _, _ in history))
        # The row of the balance decides: when it already exists, its history does too.
        if session.scalar(balance.on_conflict_do_nothing().returning(Balance.product_id)) is None:
            continue
        for change, reason, moment in history:
            session.add(Movement(**place, change=change, reason=reason, created_at=datetime.fromisoformat(moment)))
            added += 1
        session.flush()
    return added


def main() -> None:
    settings = load_settings()
    if not settings.practice:
        raise SystemExit(f"The sample people have a public password. Load them only with {ENVIRONMENT}={PRACTICE}.")
    engine = build_engine(settings.database_url)
    with Session(engine) as session, session.begin():
        added = seed(session)
    engine.dispose()
    print(f"{added} movements added.")


if __name__ == "__main__":
    main()
