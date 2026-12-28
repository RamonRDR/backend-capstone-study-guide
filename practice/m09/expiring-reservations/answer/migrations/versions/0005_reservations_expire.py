"""reservations expire"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

STATE = op.f("reservations_known_state")


def upgrade() -> None:
    # The time of the old reservations starts now: nobody told those customers that there was a limit.
    # The default stays, because version 1.0 still writes reservations and does not know this column.
    op.add_column("reservations", sa.Column("expires_at", sa.DateTime(timezone=True),
                                            server_default=sa.text("now() + interval '48 hours'"), nullable=False))
    op.drop_constraint(STATE, "reservations", type_="check")
    op.create_check_constraint(STATE, "reservations", "state IN ('open', 'released', 'delivered', 'expired')")


def downgrade() -> None:
    """It fails while a row is 'expired': the old rule has no word for it, and someone must choose one."""
    op.drop_constraint(STATE, "reservations", type_="check")
    op.create_check_constraint(STATE, "reservations", "state IN ('open', 'released', 'delivered')")
    op.drop_column("reservations", "expires_at")
