"""the lines of files that were already recorded"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "imported_lines",
        sa.Column("reference", sa.String(40), nullable=False),
        sa.Column("content", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("reference", name="imported_lines_pk"),
    )


def downgrade() -> None:
    """It forgets which lines were recorded: after it, an old file sent again would be recorded twice."""
    op.drop_table("imported_lines")
