# Table Change without Data Loss: solução

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Arquivos

As duas migrações são duas entregas. Elas estão juntas aqui só para que o verificador percorra o caminho inteiro. O contrato da API não mudou, então o `contract.json` fica como está.

[`app/models.py`](../../../practice/m09/table-change-without-data-loss/answer/app/models.py)

```diff
@@ -84,4 +84,13 @@
 
 
+class Order(Base):
+    """The number of an order of a customer, written in one way: no spaces around it, and capital letters."""
+    __tablename__ = "orders"
+    __table_args__ = (CheckConstraint("number = upper(btrim(number)) AND number <> ''", name="one_way_to_write"),)
+
+    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
+    number: Mapped[str] = mapped_column(String(40), unique=True)
+
+
 class Reservation(Base):
     """Units set aside. While it is open, they stay in the balance and are not available."""
@@ -98,5 +107,5 @@
     warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"))
     quantity: Mapped[int]
-    reference: Mapped[str] = mapped_column(String(40))
+    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
     state: Mapped[str] = mapped_column(String(20), server_default="open")
     created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
```

[`app/stock.py`](../../../practice/m09/table-change-without-data-loss/answer/app/stock.py)

```diff
@@ -10,5 +10,5 @@
 from app.catalog import product_id, warehouse_id
 from app.database import transaction
-from app.models import Balance, Movement, Product, RequestKey, Reservation, Warehouse
+from app.models import Balance, Movement, Order, Product, RequestKey, Reservation, Warehouse
 
 
@@ -83,4 +83,11 @@
 
 
+def order_of(session: Session, reference: str) -> tuple[int, str]:
+    """The id and the number of the order that someone typed. PostgreSQL applies the rule, as in the migrations."""
+    number = func.coalesce(func.nullif(func.upper(func.btrim(reference)), ""), "NO-NUMBER")
+    session.execute(insert(Order).values(number=number).on_conflict_do_nothing())
+    return session.execute(select(Order.id, Order.number).where(Order.number == number)).one()
+
+
 def reserve(engine: Engine, person: Person, sku: str, warehouse: str, quantity: int, reference: str,
             key: str | None = None) -> dict:
@@ -92,8 +99,9 @@
         # The balance does not change. The rule only says whether these units could leave.
         rules.balance_after(balance, reserved_units(session, *place.values()), -quantity, sku, warehouse)
+        order, written = order_of(session, reference)
         number = session.scalar(insert(Reservation).values(
-            **place, quantity=quantity, reference=reference, created_by=person.id).returning(Reservation.id))
+            **place, quantity=quantity, order_id=order, created_by=person.id).returning(Reservation.id))
         return {"id": number, "sku": sku, "warehouse": warehouse, "quantity": quantity,
-                "reference": reference, "state": rules.OPEN}
+                "reference": written, "state": rules.OPEN}
 
     with transaction(engine) as session:
@@ -103,5 +111,6 @@
 def read_reservation(session: Session, number: int, lock: bool = False) -> dict:
     query = (select(Reservation.id, Product.sku, Warehouse.code.label("warehouse"), Reservation.quantity,
-                    Reservation.reference, Reservation.state)
+                    Order.number.label("reference"), Reservation.state)
+             .join(Order, Order.id == Reservation.order_id)
              .join(Product, Product.id == Reservation.product_id)
              .join(Warehouse, Warehouse.id == Reservation.warehouse_id)
```

[`migrations/versions/0005_orders_expand.py`](../../../practice/m09/table-change-without-data-loss/answer/migrations/versions/0005_orders_expand.py)

```python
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
```

[`migrations/versions/0006_orders_contract.py`](../../../practice/m09/table-change-without-data-loss/answer/migrations/versions/0006_orders_contract.py)

```python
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
```

## Verificação

Executado no Linux com PostgreSQL 17 em Docker. Depois da `0005`, com o texto antigo entre colchetes para os espaços ficarem visíveis:

```text
id  reference    number
1   [ORDER-7]    ORDER-7
2   [ order-7 ]  ORDER-7
3   [Order-7]    ORDER-7
4   [ORDER-8]    ORDER-8
5   [   ]        NO-NUMBER
6   []           NO-NUMBER
7   [blue bag]   BLUE BAG
(7 rows)
```

Depois uma ligação foi esvaziada à mão, e o último passo foi tentado:

```text
python tools/sql.py "UPDATE reservations SET order_id = NULL WHERE id = 4"
UPDATE 1
python -m alembic upgrade 0006
RuntimeError: 1 reservations do not agree with their order. Nothing was removed.
python -m alembic current
0005
```

Com mais 100.000 reservas, a `0005` levou 1,4 segundo e a `0006` levou 0,6 nesta máquina, com o início do Alembic incluído. Meça com uma cópia dos seus dados antes de escolher a hora. O verificador e a suíte:

```text
m09/table-change-without-data-loss: 0 problem(s).
0 breaking change(s).
204 passed in 16.22s
```

## Decisões

O plano, que é o verdadeiro produto deste projeto:

| Momento | Faça | Continue quando | Volta |
|---|---|---|---|
| Dia 1 | Uma cópia dos dados e depois `python -m alembic upgrade 0005`, com o 1.0 vendendo | O 1.0 fez uma reserva, e ela tem um pedido | `downgrade 0004` não perde nada |
| Dia 1 | Inicie a versão nova | Uma reserva da versão nova aparece no 1.0 | Inicie o 1.0 de novo |
| Uma semana depois | Outra cópia e depois `python -m alembic upgrade 0006` | Ela não recusou, e `/ready` responde 200 | `downgrade 0005` devolve os números, e nunca os textos originais |

- **A `0006` não pode estar na primeira imagem.** O serviço `migrate` do `compose.yaml` executa `upgrade head`. Se os dois arquivos estão lá, o primeiro dia remove a coluna embaixo da versão 1.0. Guarde o segundo em um branch até chegar a semana dele.
- **Um gatilho, por tempo limitado.** É código que ninguém vê ao ler o serviço, e isso é um bom motivo para evitá-lo como hábito. Aqui ele substitui uma versão inteira no meio, e a `0006` o remove. Um gatilho sem data para sair seria uma decisão ruim.
- **O gatilho e a cópia entram na mesma transação.** A tabela fica fechada nesse meio-tempo, então nenhuma reserva chega entre os dois. Em duas transações, com a cópia primeiro, o 1.0 poderia gravar uma reserva que ninguém copia.
- **O último passo compara, e não só conta ligações vazias.** Alguém pode corrigir uma `reference` à mão com SQL durante a semana. O gatilho só olha inserções, então essa ligação estaria errada, e não vazia.
- **`NO-NUMBER` é um pedido de verdade.** A outra opção era permitir uma reserva sem pedido, e aí toda consulta do futuro tem um caso a mais. A Marina pode vê-las em um lugar só e corrigi-las.

## O que ficou de fora

O próprio dia, uma rota para pedidos e a correção de textos como `BLUE BAG`. Uma migração que adivinha que pedido é "a sacola azul" inventaria dados. Entregue a lista à Marina, que hoje tem uma linha, e deixe uma pessoa decidir.

Há uma perda, e ela é aceita: depois da `0006`, ninguém consegue saber que alguém digitou `" order-7 "` com um espaço. Se o texto exato tem valor como evidência, copie-o para outra tabela antes desse passo.

## Extensões

1. Divida em três. A migração cria a tabela, a coluna e o gatilho, e é rápida. A chave estrangeira entra como `NOT VALID` e é validada depois, sem parar as gravações. Então um comando, fora da migração, preenche alguns milhares de linhas por vez, cada grupo na sua transação, e pode ser parado e iniciado de novo porque procura `order_id IS NULL`. O último passo não muda: a comparação dele é o que prova que o comando terminou.
2. `PUT /orders/{number}/pickup-day`, com uma data, em uma coluna nova `orders.pickup_day` que pode ficar vazia. Ela recusa `NO-NUMBER`, porque esse pedido é de muitos clientes e não tem um dia. A coluna agora é simples, e a mudança foi para isso.

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para o projeto](../README.pt-BR.md)
