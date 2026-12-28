"""why something came back"""
import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Nobody asked the customers of the first returns, so the database says exactly that, and does not invent a reason.
    op.add_column("returns", sa.Column("reason", sa.String(20), server_default="not-recorded", nullable=False))
    op.alter_column("returns", "reason", server_default=None)


def downgrade() -> None:
    op.drop_column("returns", "reason")
