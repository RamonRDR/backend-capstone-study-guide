"""users, tokens and who did each change"""
import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("username", sa.String(40), nullable=False),
        sa.Column("password", sa.String(200), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="users_pk"),
        sa.UniqueConstraint("username", name="users_username_unique"),
        sa.CheckConstraint("role IN ('seller', 'manager')", name=op.f("users_known_role")),
    )
    op.create_table(
        "tokens",
        sa.Column("hash", sa.String(64), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("hash", name="tokens_pk"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="tokens_user_id_fk"),
    )
    # They stay empty in the rows from before the login: nobody knows who did those, and the database must not invent it.
    for table, column in (("movements", "user_id"), ("reservations", "created_by"), ("reservations", "closed_by")):
        op.add_column(table, sa.Column(column, sa.Integer(), nullable=True))
        op.create_foreign_key(f"{table}_{column}_fk", table, "users", [column], ["id"])


def downgrade() -> None:
    """It forgets who did each change. With real data, keep a copy first."""
    op.drop_column("reservations", "closed_by")
    op.drop_column("reservations", "created_by")
    op.drop_column("movements", "user_id")
    op.drop_table("tokens")
    op.drop_table("users")
