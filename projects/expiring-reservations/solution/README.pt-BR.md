# Expiring Reservations: solução

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Arquivos

O núcleo é pequeno: `SET_ASIDE` em `app/catalog.py`, o relógio em `read_reservation` e uma instrução em `expire_reservations`. O `tools/defects.json` muda porque um dos defeitos dele procurava o texto antigo.

[`app/catalog.py`](../../../practice/m09/expiring-reservations/answer/app/catalog.py)

```diff
@@ -7,4 +7,9 @@
 from app.models import Balance, Movement, Product, Reservation, User, Warehouse
 from app.rules import MANAGER, OPEN, AlreadyExists, NotFound
+
+
+# The only definition of "set aside". Time alone gives the units back: nobody has to write anything for that.
+# The clock is read now, and not at the start of the transaction, which may have waited for a lock.
+SET_ASIDE = (Reservation.state == OPEN) & (Reservation.expires_at > func.clock_timestamp())
 
 
@@ -50,5 +55,5 @@
     quantity = select(func.sum(Balance.quantity)).where(Balance.product_id == Product.id).scalar_subquery()
     reserved = select(func.sum(Reservation.quantity)).where(
-        Reservation.product_id == Product.id, Reservation.state == OPEN).scalar_subquery()
+        Reservation.product_id == Product.id, SET_ASIDE).scalar_subquery()
     query = select(Product.sku, Product.name, func.coalesce(quantity, 0).label("quantity"),
                    (func.coalesce(quantity, 0) - func.coalesce(reserved, 0)).label("available"))
@@ -64,6 +69,5 @@
         product = product_id(session, sku)
         reserved = select(func.sum(Reservation.quantity)).where(
-            Reservation.product_id == product, Reservation.warehouse_id == Warehouse.id,
-            Reservation.state == OPEN).scalar_subquery()
+            Reservation.product_id == product, Reservation.warehouse_id == Warehouse.id, SET_ASIDE).scalar_subquery()
         quantity = func.coalesce(Balance.quantity, 0)
         rows = session.execute(
```

[`app/expire.py`](../../../practice/m09/expiring-reservations/answer/app/expire.py)

```python
"""Write in the table which reservations expired. Run it once a day, or never: python -m app.expire"""
from app.database import build_engine
from app.settings import load_settings
from app.stock import expire_reservations


def main() -> None:
    engine = build_engine(load_settings().database_url)
    count = expire_reservations(engine)
    engine.dispose()
    print(f"{count} reservations expired.")


if __name__ == "__main__":
    main()
```

[`app/models.py`](../../../practice/m09/expiring-reservations/answer/app/models.py)

```diff
@@ -85,9 +85,9 @@
 
 class Reservation(Base):
-    """Units set aside. While it is open, they stay in the balance and are not available."""
+    """Units set aside. While it is open and its time has not passed, they stay in the balance and are not available."""
     __tablename__ = "reservations"
     __table_args__ = (
         CheckConstraint("quantity > 0", name="something_aside"),
-        CheckConstraint("state IN ('open', 'released', 'delivered')", name="known_state"),
+        CheckConstraint("state IN ('open', 'released', 'delivered', 'expired')", name="known_state"),
         # Only the open ones are added up, and they are few.
         Index("reservations_open", "product_id", "warehouse_id", postgresql_where=text("state = 'open'")),
@@ -100,4 +100,5 @@
     reference: Mapped[str] = mapped_column(String(40))
     state: Mapped[str] = mapped_column(String(20), server_default="open")
+    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now() + interval '48 hours'"))
     created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
     closed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
```

[`app/rules.py`](../../../practice/m09/expiring-reservations/answer/app/rules.py)

```diff
@@ -4,5 +4,6 @@
 SELLER, MANAGER = "seller", "manager"
 USERNAME, LONGEST_NAME = r"^[a-z0-9]+([.-][a-z0-9]+)*$", 40  # who adds a person and who logs in follow the same rule
-OPEN, RELEASED, DELIVERED = "open", "released", "delivered"
+OPEN, RELEASED, DELIVERED, EXPIRED = "open", "released", "delivered", "expired"
+HOURS, MOST_HOURS = 48, 7 * 24  # how long units stay aside, and the longest that someone may ask for
 
 
```

[`app/schemas.py`](../../../practice/m09/expiring-reservations/answer/app/schemas.py)

```diff
@@ -5,5 +5,5 @@
 from pydantic import BaseModel, ConfigDict, Field
 
-from app.rules import LONGEST_NAME, USERNAME
+from app.rules import HOURS, LONGEST_NAME, MOST_HOURS, USERNAME
 
 CODE = r"^[A-Z0-9]+(-[A-Z0-9]+)*$"
@@ -91,4 +91,5 @@
     quantity: Units
     reference: Reference
+    hours: Annotated[int, Field(ge=1, le=MOST_HOURS, description="How long the units stay aside.")] = HOURS
 
 
@@ -99,5 +100,6 @@
     quantity: int
     reference: str
-    state: Literal["open", "released", "delivered"]
+    state: Literal["open", "released", "delivered", "expired"]
+    expires_at: datetime
 
 
```

[`app/stock.py`](../../../practice/m09/expiring-reservations/answer/app/stock.py)

```diff
@@ -1,4 +1,5 @@
 """What changes the stock. Each function is one transaction: read with a lock, ask the rules, write."""
 from collections.abc import Callable
+from datetime import timedelta
 
 from sqlalchemy import Engine, func, select, update
@@ -8,5 +9,5 @@
 from app import rules
 from app.access import Person
-from app.catalog import product_id, warehouse_id
+from app.catalog import SET_ASIDE, product_id, warehouse_id
 from app.database import transaction
 from app.models import Balance, Movement, Product, RequestKey, Reservation, Warehouse
@@ -40,6 +41,6 @@
 
 def reserved_units(session: Session, product: int, warehouse: int) -> int:
-    return session.scalar(select(func.coalesce(func.sum(Reservation.quantity), 0)).filter_by(
-        product_id=product, warehouse_id=warehouse, state=rules.OPEN))
+    return session.scalar(select(func.coalesce(func.sum(Reservation.quantity), 0)).where(
+        Reservation.product_id == product, Reservation.warehouse_id == warehouse, SET_ASIDE))
 
 
@@ -84,5 +85,5 @@
 
 def reserve(engine: Engine, person: Person, sku: str, warehouse: str, quantity: int, reference: str,
-            key: str | None = None) -> dict:
+            hours: int = rules.HOURS, key: str | None = None) -> dict:
     rules.check_units(quantity)
 
@@ -92,16 +93,18 @@
         # The balance does not change. The rule only says whether these units could leave.
         rules.balance_after(balance, reserved_units(session, *place.values()), -quantity, sku, warehouse)
-        number = session.scalar(insert(Reservation).values(
-            **place, quantity=quantity, reference=reference, created_by=person.id).returning(Reservation.id))
+        number, expires_at = session.execute(insert(Reservation).values(
+            **place, quantity=quantity, reference=reference, created_by=person.id,
+            expires_at=func.now() + timedelta(hours=hours)).returning(Reservation.id, Reservation.expires_at)).one()
         return {"id": number, "sku": sku, "warehouse": warehouse, "quantity": quantity,
-                "reference": reference, "state": rules.OPEN}
+                "reference": reference, "state": rules.OPEN, "expires_at": expires_at.isoformat()}
 
     with transaction(engine) as session:
-        return once(session, key, {"by": person.id, "reservation": [sku, warehouse, quantity, reference]}, work)
+        return once(session, key, {"by": person.id, "reservation": [sku, warehouse, quantity, reference, hours]}, work)
 
 
 def read_reservation(session: Session, number: int, lock: bool = False) -> dict:
+    """With its state of this moment: an open one whose time has passed is already expired, also before the row says so."""
     query = (select(Reservation.id, Product.sku, Warehouse.code.label("warehouse"), Reservation.quantity,
-                    Reservation.reference, Reservation.state)
+                    Reservation.reference, Reservation.state, Reservation.expires_at)
              .join(Product, Product.id == Reservation.product_id)
              .join(Warehouse, Warehouse.id == Reservation.warehouse_id)
@@ -112,5 +115,9 @@
     if found is None:
         raise rules.NotFound(f"There is no reservation {number}.")
-    return dict(found._mapping)
+    found = dict(found._mapping)
+    # Asked only now, when the lock was obtained. now() is the start of the transaction, from before the wait.
+    if found["state"] == rules.OPEN and found["expires_at"] <= session.scalar(select(func.clock_timestamp())):
+        found["state"] = rules.EXPIRED
+    return found
 
 
@@ -130,2 +137,13 @@
             change_balance(session, person, found["sku"], found["warehouse"], -found["quantity"], rules.SALE)
         return found | {"state": state}
+
+
+def expire_reservations(engine: Engine) -> int:
+    """Write "expired" in the open reservations whose time has passed, and return how many. The stock does not wait for this.
+
+    One statement: a row that a delivery is closing is checked again after the wait, and is not open any more.
+    """
+    with transaction(engine) as session:
+        return len(session.execute(update(Reservation).where(
+            Reservation.state == rules.OPEN, Reservation.expires_at <= func.now())
+            .values(state=rules.EXPIRED).returning(Reservation.id)).all())
```

[`contract.json`](../../../practice/m09/expiring-reservations/answer/contract.json)

```diff
@@ -250,4 +250,12 @@
         "additionalProperties": false,
         "properties": {
+          "hours": {
+            "default": 48,
+            "description": "How long the units stay aside.",
+            "maximum": 168.0,
+            "minimum": 1.0,
+            "title": "Hours",
+            "type": "integer"
+          },
           "quantity": {
             "description": "At least 1.",
@@ -515,4 +523,9 @@
       "Reservation": {
         "properties": {
+          "expires_at": {
+            "format": "date-time",
+            "title": "Expires At",
+            "type": "string"
+          },
           "id": {
             "title": "Id",
@@ -535,5 +548,6 @@
               "open",
               "released",
-              "delivered"
+              "delivered",
+              "expired"
             ],
             "title": "State",
@@ -551,5 +565,6 @@
           "quantity",
           "reference",
-          "state"
+          "state",
+          "expires_at"
         ],
         "title": "Reservation",
```

[`migrations/versions/0005_reservations_expire.py`](../../../practice/m09/expiring-reservations/answer/migrations/versions/0005_reservations_expire.py)

```python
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
```

[`tests/test_expiry.py`](../../../practice/m09/expiring-reservations/answer/tests/test_expiry.py)

```python
"""Reservations with a time limit. Time passes by changing the row, never by waiting."""
from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy import text

from app import stock
from tests.test_simultaneous import wait_for_someone_blocked
from tests.test_stock import refusal, sell, set_aside, units


def time_passes(engine, number):
    with engine.begin() as connection:
        connection.execute(text("UPDATE reservations SET expires_at = now() - interval '1 second' WHERE id = :id"), {"id": number})


@pytest.fixture
def expired(shop, engine):
    """20 of the 25 lamps were set aside, and nobody came."""
    number = set_aside(shop, 20).json()["id"]
    assert units(shop)[0] == (25, 5)
    time_passes(engine, number)
    return number


def test_time_gives_the_units_back_without_any_command(shop, expired):
    assert units(shop)[0] == (25, 25)
    assert shop.get(f"/reservations/{expired}").json()["state"] == "expired"
    assert sell(shop, 25).status_code == 201


@pytest.mark.parametrize("action", ["deliver", "release"])
def test_an_expired_reservation_cannot_be_closed(shop, expired, action):
    response = shop.post(f"/reservations/{expired}/{action}")
    assert refusal(response) == (409, "reservation-closed") and response.json()["state"] == "expired"
    assert units(shop)[0] == (25, 25)


def test_the_command_writes_each_one_once(shop, engine, expired):
    kept = set_aside(shop, 5).json()["id"]
    assert (stock.expire_reservations(engine), stock.expire_reservations(engine)) == (1, 0)
    assert units(shop)[0] == (25, 20) and shop.get(f"/reservations/{kept}").json()["state"] == "open"


def test_a_sale_that_waited_until_the_time_passed_receives_the_units(shop, engine):
    number = set_aside(shop, 20).json()["id"]
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text("SELECT quantity FROM balances FOR UPDATE"))
        sale = pool.submit(sell, shop, 25)
        try:
            wait_for_someone_blocked(first)
            first.execute(text("UPDATE reservations SET expires_at = clock_timestamp() WHERE id = :id"), {"id": number})
        finally:
            first.commit()
        assert sale.result(timeout=10).status_code == 201


def test_a_delivery_that_waited_too_long_is_refused(shop, engine):
    number = set_aside(shop, 20).json()["id"]
    with ThreadPoolExecutor(1) as pool, engine.connect() as first:
        first.execute(text("SELECT id FROM reservations WHERE id = :id FOR UPDATE"), {"id": number})
        delivery = pool.submit(shop.post, f"/reservations/{number}/deliver")
        try:
            wait_for_someone_blocked(first)
            first.execute(text("UPDATE reservations SET expires_at = clock_timestamp() WHERE id = :id"), {"id": number})
        finally:
            first.commit()
        assert refusal(delivery.result(timeout=10)) == (409, "reservation-closed")
    assert units(shop)[0] == (25, 25)
```

[`tests/test_layers.py`](../../../practice/m09/expiring-reservations/answer/tests/test_layers.py)

```diff
@@ -21,4 +21,5 @@
     "catalog.py": WEB,
     "seed.py": WEB,
+    "expire.py": WEB,
     "database.py": WEB,
     "models.py": WEB | {"app.database", "app.settings"},
```

[`tools/defects.json`](../../../practice/m09/expiring-reservations/answer/tools/defects.json)

```diff
@@ -4,5 +4,5 @@
   {"name": "the state of a reservation is read without a lock", "file": "app/stock.py", "old": "found = read_reservation(session, number, lock=True)", "new": "found = read_reservation(session, number)"},
   {"name": "units set aside can be sold", "file": "app/rules.py", "old": "available = balance - reserved", "new": "available = balance"},
-  {"name": "a closed reservation still reduces the list", "file": "app/catalog.py", "old": "Reservation.product_id == Product.id, Reservation.state == OPEN", "new": "Reservation.product_id == Product.id"},
+  {"name": "a closed reservation still reduces the list", "file": "app/catalog.py", "old": "Reservation.product_id == Product.id, SET_ASIDE", "new": "Reservation.product_id == Product.id"},
   {"name": "the page repeats a movement", "file": "app/catalog.py", "old": "Movement.id < after", "new": "Movement.id <= after"},
   {"name": "a seller may correct", "file": "app/rules.py", "old": "if reason == CORRECTION:\n        check_manager(role)", "new": "if reason == CORRECTION:\n        pass"},
```

## Verificação

Executado no Linux com PostgreSQL 17 em Docker. À mão, com o prazo passando no terceiro comando (uma linha foi encurtada):

```text
python call.py ana POST /reservations sku=LAMP-E27 warehouse=NORTH quantity=20 reference=ORDER-9 hours=2
201 {"id":1,"sku":"LAMP-E27","warehouse":"NORTH","quantity":20,"reference":"ORDER-9","state":"open","expires_at":"2026-12-28T11:31:15.982076Z"}
python call.py ana GET /products/LAMP-E27/balances
200 ... {"warehouse":"NORTH","quantity":25,"available":5} ...
python tools/sql.py "UPDATE reservations SET expires_at = now() WHERE id = 1"
UPDATE 1
python call.py ana GET /products/LAMP-E27/balances
200 ... {"warehouse":"NORTH","quantity":25,"available":25} ...
python call.py ana POST /reservations/1/deliver
409 {"type":"/problems/reservation-closed","title":"The reservation is closed","status":409,"detail":"The reservation was already expired.","state":"expired"}
python -m app.expire
1 reservations expired.
python -m app.expire
0 reservations expired.
```

As unidades estavam livres antes de o comando ser executado, e o comando mudou só a palavra na tabela. O verificador, a suíte inteira e o juiz:

```text
m09/expiring-reservations: 0 problem(s).
211 passed in 14.79s
16 of 16 defects caught.
```

Os testes de requisições que se encontram foram executados 25 vezes seguidas, com o mesmo resultado em todas.

## Decisões

Quando a expiração acontece? As opções comparadas:

| Opção | Vantagem | Custo |
|---|---|---|
| Uma tarefa escreve `expired` a cada minuto | Quem lê olha só para `state` | Quando a tarefa para, unidades ficam presas e ninguém é avisado. E até um minuto está errado toda vez |
| Cada requisição primeiro escreve o que expirou | Nenhuma tarefa | Um `GET` passa a escrever, e leitores simultâneos esperam uns pelos outros |
| O tempo decide em cada leitura | Certo a cada segundo, sem nada em execução | Toda consulta precisa ter a condição, e a coluna `state` pode ficar atrasada |

- **A terceira, com um comando para os relatórios.** O dinheiro depende do que está disponível, então essa parte não pode depender de uma tarefa. Se o comando ficar uma semana sem ser executado, só um relatório atrasa.
- **`clock_timestamp()` depois do bloqueio.** No PostgreSQL, `now()` é [o início da transação](https://www.postgresql.org/docs/17/functions-datetime.html#FUNCTIONS-DATETIME-CURRENT), então uma requisição que esperou decidiria com um relógio velho. A entrega aceitaria um prazo que já passou, e a venda recusaria unidades que estão livres de novo. Resta um caso: uma venda pode levar as unidades enquanto uma entrega aceita no último instante espera pelo saldo. Então a entrega é recusada, e ninguém recebe unidades que não existem.
- **O relógio do banco, nunca o do serviço.** Duas cópias do serviço podem discordar por segundos. O banco é um só.
- **Uma instrução só no comando.** `UPDATE ... WHERE state = 'open'` espera uma entrega e então confere a linha de novo, encontra `delivered` e não mexe nela. Ler os números antes e escrever depois sobrescreveria uma venda que aconteceu.
- **48 horas novas para as reservas antigas.** Usar `created_at` seria mais coerente, e na primeira manhã tiraria unidades que um vendedor tinha prometido sem prazo.
- **O comando é também a porta que se fecha atrás de você.** A versão 1.0 não conhece a palavra `expired`, como [Voltar uma versão](../../../modules/m07/going-back/README.pt-BR.md) mostrou. Até a primeira execução de `app.expire`, nenhuma linha a tem, e voltar no código é possível. Então só o execute depois de alguns dias tranquilos.

## O que ficou de fora

Um dos encontros tem uma resposta segura e pouco elegante. Uma entrega passa na conferência no último instante, e antes que ela pegue a linha do saldo, uma venda leva as unidades que acabaram de ficar livres. A entrega é recusada com `not-enough-units`, tudo é desfeito, e nada é vendido duas vezes. O vendedor lê um motivo estranho, uma vez em muito tempo. Bloquear o saldo antes eliminaria isso, com uma consulta a mais em cada entrega.

Além disso, `hours` agora faz parte do que uma chave compara. Uma reserva enviada ao 1.0 e repetida na versão nova com a mesma `Idempotency-Key` recebe `key-reused`. Só pode acontecer nos minutos da entrega, e não muda nada no estoque.

## Extensões

1. `POST /reservations/{id}/extend` com `hours`, contadas a partir de agora. Ela usa o mesmo bloqueio e a mesma conferência: um segundo atrasado é atrasado, e a resposta é 409 com `expired`, porque as unidades já podem ser de outra pessoa. O vendedor então faz uma nova reserva, que só funciona se as unidades ainda estiverem lá. Peça um limite à Marina, ou as reservas esquecidas voltam como reservas sempre prorrogadas.
2. Uma lista de reservas abertas com menos de um dia de prazo, na ordem de `expires_at`, com a `reference`. O número do pedido basta para achar o telefone no lugar onde os pedidos ficam. O serviço não deveria guardar nomes nem telefones, porque aí teria dados pessoais para proteger, por causa de uma ligação de um minuto.

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para o projeto](../README.pt-BR.md)
