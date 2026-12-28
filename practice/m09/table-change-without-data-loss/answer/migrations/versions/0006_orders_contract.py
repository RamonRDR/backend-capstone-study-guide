"""contract: the reservations keep only the order. Run it in a later delivery, when no 1.0 is running."""
import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None

# A copy of the one in 0005, for the way back. A migration does not import another one, so that both can grow old alone.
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

WRONG = """
SELECT count(*) FROM reservations LEFT JOIN orders ON orders.id = order_id
WHERE number IS DISTINCT FROM coalesce(nullif(upper(btrim(reference)), ''), 'NO-NUMBER')
"""


def upgrade() -> None:
    """Look first, with the table closed, and remove only what is proved to exist in the other place."""
    op.execute("SET LOCAL lock_timeout = '5s'")
    op.execute("LOCK TABLE reservations IN ACCESS EXCLUSIVE MODE")
    wrong = op.get_bind().scalar(sa.text(WRONG))
    if wrong:
        raise RuntimeError(f"{wrong} reservations do not agree with their order. Nothing was removed.")
    op.execute("DROP TRIGGER reservations_translate ON reservations")
    op.execute("DROP FUNCTION reservation_order()")
    op.alter_column("reservations", "order_id", nullable=False)
    op.drop_column("reservations", "reference")


def downgrade() -> None:
    """The column returns with the number of the order. How each person had typed it is lost for ever."""
    op.execute("SET LOCAL lock_timeout = '5s'")
    op.add_column("reservations", sa.Column("reference", sa.String(40), nullable=True))
    op.execute("UPDATE reservations SET reference = orders.number FROM orders WHERE orders.id = order_id")
    op.alter_column("reservations", "reference", nullable=False)
    op.alter_column("reservations", "order_id", nullable=True)
    op.execute(TRANSLATE)
