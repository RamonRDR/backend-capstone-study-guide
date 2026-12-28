# This migration has defects on purpose. It belongs to a challenge.
"""every product has a name"""
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

NAME = "products_name_has_text"


def upgrade() -> None:
    op.execute("UPDATE products SET name = btrim(name)")
    op.execute("DELETE FROM products WHERE name = '' AND id NOT IN (SELECT product_id FROM movements)")
    op.execute("UPDATE products SET name = 'Unknown' WHERE name = ''")
    op.create_check_constraint(op.f(NAME), "products", "name <> ''")


def downgrade() -> None:
    pass
