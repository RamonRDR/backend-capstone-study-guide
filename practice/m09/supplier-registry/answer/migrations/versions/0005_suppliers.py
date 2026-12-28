"""suppliers"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "suppliers",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("code", sa.String(20), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.PrimaryKeyConstraint("id", name="suppliers_pk"),
        sa.UniqueConstraint("code", name="suppliers_code_unique"),
        sa.CheckConstraint("code ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name=op.f("suppliers_code_format")),
    )


def downgrade() -> None:
    """It deletes the suppliers. With real data, keep a copy first."""
    op.drop_table("suppliers")
