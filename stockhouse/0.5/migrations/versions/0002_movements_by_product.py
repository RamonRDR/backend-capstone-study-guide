"""index for the history of a product"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("movements_by_product", "movements", ["product_id", "id"])


def downgrade() -> None:
    op.drop_index("movements_by_product", table_name="movements")
