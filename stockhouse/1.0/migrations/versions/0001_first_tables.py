"""first tables"""
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("sku", sa.String(40), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.PrimaryKeyConstraint("id", name="products_pk"),
        sa.UniqueConstraint("sku", name="products_sku_unique"),
        sa.CheckConstraint("sku ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name=op.f("products_sku_format")),
    )
    op.create_table(
        "warehouses",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("code", sa.String(20), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.PrimaryKeyConstraint("id", name="warehouses_pk"),
        sa.UniqueConstraint("code", name="warehouses_code_unique"),
    )
    op.create_table(
        "balances",
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("warehouse_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("product_id", "warehouse_id", name="balances_pk"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], name="balances_product_id_fk"),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"], name="balances_warehouse_id_fk"),
        sa.CheckConstraint("quantity >= 0", name=op.f("balances_never_negative")),
    )
    op.create_table(
        "movements",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("warehouse_id", sa.Integer(), nullable=False),
        sa.Column("change", sa.Integer(), nullable=False),
        sa.Column("reason", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name="movements_pk"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], name="movements_product_id_fk"),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"], name="movements_warehouse_id_fk"),
        sa.CheckConstraint("change <> 0", name=op.f("movements_change_something")),
        sa.CheckConstraint("reason IN ('purchase', 'sale', 'correction')", name=op.f("movements_known_reason")),
    )


def downgrade() -> None:
    op.drop_table("movements")
    op.drop_table("balances")
    op.drop_table("warehouses")
    op.drop_table("products")
