# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
"""returns of customers"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

REASONS = "movements_known_reason"


def upgrade() -> None:
    op.drop_constraint(op.f(REASONS), "movements", type_="check")
    op.create_check_constraint(op.f(REASONS), "movements", "reason IN ('purchase', 'sale', 'correction', 'transfer', 'return')")
    op.create_table(
        "returns",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("movement_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("note", sa.String(200), nullable=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name="returns_pk"),
        sa.ForeignKeyConstraint(["movement_id"], ["movements.id"], name="returns_movement_id_fk"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="returns_user_id_fk"),
        sa.CheckConstraint("quantity > 0", name=op.f("returns_something_back")),
    )


def downgrade() -> None:
    op.drop_table("returns")
    op.drop_constraint(op.f(REASONS), "movements", type_="check")
    op.create_check_constraint(op.f(REASONS), "movements", "reason IN ('purchase', 'sale', 'correction', 'transfer')")
