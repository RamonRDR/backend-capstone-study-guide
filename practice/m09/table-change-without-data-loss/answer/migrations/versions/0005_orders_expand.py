"""expand: an order gets a table, and both versions can write"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

# Until the next step, each version finds the column that it knows. The database translates, not the services.
TRANSLATE = """
CREATE FUNCTION reservation_order() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE wanted text := coalesce(nullif(upper(btrim(NEW.reference)), ''), 'NO-NUMBER');
BEGIN
    IF NEW.order_id IS NULL THEN  -- version 1.0 wrote it
        INSERT INTO orders (number) VALUES (wanted) ON CONFLICT DO NOTHING;
        SELECT id INTO NEW.order_id FROM orders WHERE number = wanted;
    ELSIF NEW.reference IS NULL THEN  -- the new version wrote it
        SELECT number INTO NEW.reference FROM orders WHERE id = NEW.order_id;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER reservations_translate BEFORE INSERT ON reservations FOR EACH ROW EXECUTE FUNCTION reservation_order();
"""


def upgrade() -> None:
    op.execute("SET LOCAL lock_timeout = '5s'")  # give up and try later, in place of making the whole shop wait
    op.create_table(
        "orders",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("number", sa.String(40), nullable=False),
        sa.PrimaryKeyConstraint("id", name="orders_pk"),
        sa.UniqueConstraint("number", name="orders_number_unique"),
        sa.CheckConstraint("number = upper(btrim(number)) AND number <> ''", name=op.f("orders_one_way_to_write")),
    )
    op.add_column("reservations", sa.Column("order_id", sa.Integer(), nullable=True))
    # The trigger enters in the same transaction as the copy, so no reservation can arrive between the two.
    op.execute(TRANSLATE)
    op.execute("""
        INSERT INTO orders (number)
        SELECT DISTINCT coalesce(nullif(upper(btrim(reference)), ''), 'NO-NUMBER') AS number FROM reservations ORDER BY number
    """)
    op.execute("""
        UPDATE reservations SET order_id = orders.id FROM orders
        WHERE orders.number = coalesce(nullif(upper(btrim(reference)), ''), 'NO-NUMBER')
    """)
    op.create_foreign_key("reservations_order_id_fk", "reservations", "orders", ["order_id"], ["id"])


def downgrade() -> None:
    """Nothing is lost: the column "reference" was never touched, and the new version filled it too."""
    op.execute("DROP TRIGGER reservations_translate ON reservations")
    op.execute("DROP FUNCTION reservation_order()")
    op.drop_column("reservations", "order_id")
    op.drop_table("orders")
