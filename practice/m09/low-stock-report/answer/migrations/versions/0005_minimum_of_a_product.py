"""the minimum of a product"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # The default fills the old rows, and lets version 1.0 add products while it still runs.
    op.add_column("products", sa.Column("minimum", sa.Integer(), server_default=sa.text("0"), nullable=False))
    op.create_check_constraint(op.f("products_minimum_not_negative"), "products", "minimum >= 0")


def downgrade() -> None:
    """It forgets every minimum. With real data, keep a copy first."""
    op.drop_column("products", "minimum")
