"""every product has a name"""
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

NAME = "products_name_has_text"


def upgrade() -> None:
    # The code is the only thing that the shop surely knows about these products.
    op.execute("UPDATE products SET name = sku WHERE btrim(name) = ''")
    op.create_check_constraint(op.f(NAME), "products", "btrim(name) <> ''")


def downgrade() -> None:
    """The rule goes away. The names stay: a product called by its code is better than one without a name."""
    op.drop_constraint(op.f(NAME), "products", type_="check")
