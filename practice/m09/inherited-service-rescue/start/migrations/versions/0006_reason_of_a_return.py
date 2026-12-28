# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
"""why something came back"""
import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("returns", sa.Column("reason", sa.String(20), nullable=False))


def downgrade() -> None:
    op.drop_column("returns", "reason")
