import pytest
from alembic import command
from sqlalchemy import func, inspect, select, text
from sqlalchemy.exc import IntegrityError

from app.models import Balance, Movement
from app.seed import seed


def test_the_migrations_and_the_models_agree(alembic, engine):
    command.check(alembic)


def test_the_migrations_go_down_and_up_again(alembic, engine):
    command.downgrade(alembic, "base")
    assert inspect(engine).get_table_names() == ["alembic_version"]
    command.upgrade(alembic, "head")
    assert len(inspect(engine).get_table_names()) == 5


def test_a_second_seed_adds_nothing(session):
    before = session.scalar(select(func.count()).select_from(Movement))
    assert seed(session) == 0
    assert session.scalar(select(func.count()).select_from(Movement)) == before == 7


@pytest.mark.parametrize(("statement", "constraint"), [
    ("INSERT INTO products (sku, name) VALUES ('LAMP-E27', 'Again')", "products_sku_unique"),
    ("INSERT INTO products (sku, name) VALUES ('lamp e27', 'Wrong format')", "products_sku_format"),
    ("UPDATE balances SET quantity = -1", "balances_never_negative"),
    ("INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT product_id, warehouse_id, 0, 'sale' FROM balances",
     "movements_change_something"),
    ("INSERT INTO movements (product_id, warehouse_id, change, reason) SELECT product_id, warehouse_id, 1, 'gift' FROM balances",
     "movements_known_reason"),
    ("INSERT INTO movements (product_id, warehouse_id, change, reason) VALUES (0, 0, 1, 'sale')", "movements_product_id_fk"),
    ("DELETE FROM warehouses", "balances_warehouse_id_fk"),
])
def test_the_database_refuses(session, statement, constraint):
    with pytest.raises(IntegrityError) as error:
        session.execute(text(statement))
    assert error.value.orig.diag.constraint_name == constraint


def test_the_same_product_has_one_balance_in_each_warehouse(session):
    assert session.scalar(select(func.count()).select_from(Balance)) == 3
