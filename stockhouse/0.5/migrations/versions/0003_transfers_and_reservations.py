"""transfers, reservations and repeated requests"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

REASONS = "movements_known_reason"


def upgrade() -> None:
    op.drop_constraint(op.f(REASONS), "movements", type_="check")
    op.create_check_constraint(op.f(REASONS), "movements", "reason IN ('purchase', 'sale', 'correction', 'transfer')")
    op.create_table(
        "reservations",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("warehouse_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("reference", sa.String(40), nullable=False),
        sa.Column("state", sa.String(20), server_default="open", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name="reservations_pk"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], name="reservations_product_id_fk"),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"], name="reservations_warehouse_id_fk"),
        sa.CheckConstraint("quantity > 0", name=op.f("reservations_something_aside")),
        sa.CheckConstraint("state IN ('open', 'released', 'delivered')", name=op.f("reservations_known_state")),
    )
    op.create_index("reservations_open", "reservations", ["product_id", "warehouse_id"],
                    postgresql_where=sa.text("state = 'open'"))
    op.create_table(
        "request_keys",
        sa.Column("key", sa.String(80), nullable=False),
        sa.Column("request", postgresql.JSONB(), nullable=False),
        sa.Column("answer", postgresql.JSONB(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("key", name="request_keys_pk"),
    )


def downgrade() -> None:
    """It fails when a transfer was already recorded: the old rule has no reason for it, and history is not deleted."""
    op.drop_table("request_keys")
    op.drop_table("reservations")
    op.drop_constraint(op.f(REASONS), "movements", type_="check")
    op.create_check_constraint(op.f(REASONS), "movements", "reason IN ('purchase', 'sale', 'correction')")
