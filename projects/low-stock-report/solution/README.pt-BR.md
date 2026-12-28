# Low Stock Report: solução

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Arquivos

A tabela certa: `PLUG-3` tem 5 disponíveis e faltam 5, `FUSE-16` tem 0 e faltam 6, e `CLAMP-2` tem 7 e falta 1. `TAPE-5` tem 5, exatamente o mínimo, e `BULB-9` não tem mínimo, então os dois ficam fora. O `contract.json` é gerado e não aparece aqui: execute `python tools/contract.py save`.

[`app/catalog.py`](../../../practice/m09/low-stock-report/answer/app/catalog.py)

```diff
@@ -1,6 +1,7 @@
 """Products and warehouses: record them, find them and list them."""
-from sqlalchemy import Engine, func, select
+from sqlalchemy import Engine, func, select, update
 from sqlalchemy.dialects.postgresql import insert
 from sqlalchemy.orm import Session
+from sqlalchemy.sql import ColumnElement
 
 from app.database import transaction
@@ -46,11 +47,37 @@
 
 
-def list_products(engine: Engine, after: str | None, limit: int) -> dict:
-    """Each product with its units in all the warehouses: the list that helps to decide what to buy."""
+def set_minimum(engine: Engine, sku: str, minimum: int) -> dict:
+    with transaction(engine) as session:
+        if session.scalar(update(Product).where(Product.sku == sku).values(minimum=minimum).returning(Product.id)) is None:
+            raise NotFound(f"There is no product {sku}.")
+    return {"sku": sku, "minimum": minimum}
+
+
+def product_units() -> tuple[ColumnElement[int], ColumnElement[int]]:
+    """The quantity and the available units of a product in all the warehouses.
+
+    Two separate sums: joining balances and reservations would repeat each balance once for each reservation.
+    """
     quantity = select(func.sum(Balance.quantity)).where(Balance.product_id == Product.id).scalar_subquery()
     reserved = select(func.sum(Reservation.quantity)).where(
         Reservation.product_id == Product.id, Reservation.state == OPEN).scalar_subquery()
-    query = select(Product.sku, Product.name, func.coalesce(quantity, 0).label("quantity"),
-                   (func.coalesce(quantity, 0) - func.coalesce(reserved, 0)).label("available"))
+    return func.coalesce(quantity, 0), func.coalesce(quantity, 0) - func.coalesce(reserved, 0)
+
+
+def list_products(engine: Engine, after: str | None, limit: int) -> dict:
+    """Each product with its units in all the warehouses."""
+    quantity, available = product_units()
+    query = select(Product.sku, Product.name, quantity.label("quantity"), available.label("available"))
+    if after is not None:
+        query = query.where(Product.sku > after)
+    with transaction(engine) as session:
+        return page(session.execute(query.order_by(Product.sku).limit(limit + 1)).all(), limit, "sku")
+
+
+def list_low_stock(engine: Engine, after: str | None, limit: int) -> dict:
+    """The products with less than their minimum, and how many units are missing."""
+    available = product_units()[1]
+    query = select(Product.sku, Product.name, available.label("available"), Product.minimum,
+                   (Product.minimum - available).label("missing")).where(available < Product.minimum)
     if after is not None:
         query = query.where(Product.sku > after)
```

[`app/models.py`](../../../practice/m09/low-stock-report/answer/app/models.py)

```diff
@@ -41,9 +41,13 @@
 class Product(Base):
     __tablename__ = "products"
-    __table_args__ = (CheckConstraint("sku ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name="sku_format"),)
+    __table_args__ = (
+        CheckConstraint("sku ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name="sku_format"),
+        CheckConstraint("minimum >= 0", name="minimum_not_negative"),
+    )
 
     id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
     sku: Mapped[str] = mapped_column(String(40), unique=True)
     name: Mapped[str] = mapped_column(String(200))
+    minimum: Mapped[int] = mapped_column(server_default=text("0"))  # 0 means that nobody asked for a warning
 
 
```

[`app/routes.py`](../../../practice/m09/low-stock-report/answer/app/routes.py)

```diff
@@ -87,4 +87,16 @@
 
 
+@private.put("/products/{sku}/minimum", response_model=schemas.ProductMinimum, responses=refusals(403, 404, 422),
+             dependencies=MANAGERS)
+def set_minimum(sku: SkuInPath, body: schemas.Minimum, database: Database) -> dict:
+    return catalog.set_minimum(database, sku, body.minimum)
+
+
+@private.get("/reports/low-stock", response_model=schemas.LowStockPage, responses=refusals(422))
+def list_low_stock(database: Database, after: schemas.Sku | None = None, limit: Limit = 50) -> dict:
+    """What to buy: the products with fewer available units than their minimum, in the order of the codes."""
+    return catalog.list_low_stock(database, after, limit)
+
+
 @private.get("/products/{sku}/balances", response_model=schemas.Balances, responses=refusals(404, 422))
 def list_balances(sku: SkuInPath, database: Database) -> dict:
```

[`app/schemas.py`](../../../practice/m09/low-stock-report/answer/app/schemas.py)

```diff
@@ -42,4 +42,13 @@
     sku: str
     name: str
+
+
+class Minimum(Body):
+    minimum: Annotated[int, Field(ge=0, le=MOST, description="0 turns the warning off.")]
+
+
+class ProductMinimum(BaseModel):
+    sku: str
+    minimum: int
 
 
@@ -112,4 +121,15 @@
 
 
+class LowStockLine(Product):
+    available: int
+    minimum: int
+    missing: int
+
+
+class LowStockPage(BaseModel):
+    items: list[LowStockLine]
+    next: str | None
+
+
 class BalanceLine(BaseModel):
     warehouse: str
```

[`migrations/versions/0005_minimum_of_a_product.py`](../../../practice/m09/low-stock-report/answer/migrations/versions/0005_minimum_of_a_product.py)

```python
"""the minimum of a product"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # The default fills the old rows, and lets version 1.0 add products while it still runs.
    op.add_column("products", sa.Column("minimum", sa.Integer(), server_default=sa.text("0"), nullable=False))
    op.create_check_constraint(op.f("products_minimum_not_negative"), "products", "minimum >= 0")


def downgrade() -> None:
    """It forgets every minimum. With real data, keep a copy first."""
    op.drop_column("products", "minimum")
```

[`queries/what-to-buy.sql`](../../../practice/m09/low-stock-report/answer/queries/what-to-buy.sql)

```diff
@@ -1,10 +1,12 @@
--- What must be bought? The first version of a colleague, with defects on purpose.
--- It needs the column products.minimum, which does not exist yet.
-SELECT p.sku, sum(b.quantity) - sum(r.quantity) AS available, p.minimum,
-       p.minimum - (sum(b.quantity) - sum(r.quantity)) AS missing
-FROM products AS p
-JOIN balances AS b ON b.product_id = p.id
-JOIN reservations AS r ON r.product_id = p.id
-GROUP BY p.id
-HAVING sum(b.quantity) - sum(r.quantity) <= p.minimum
-ORDER BY p.sku;
+-- What must be bought? The products with fewer available units than their minimum, in all the warehouses together.
+-- Each table is added up alone, before the join. A product without any balance has 0.
+SELECT sku, available, minimum, minimum - available AS missing
+FROM (
+    SELECT p.sku, p.minimum, coalesce(b.units, 0) - coalesce(r.units, 0) AS available
+    FROM products AS p
+    LEFT JOIN (SELECT product_id, sum(quantity) AS units FROM balances GROUP BY product_id) AS b ON b.product_id = p.id
+    LEFT JOIN (SELECT product_id, sum(quantity) AS units FROM reservations WHERE state = 'open' GROUP BY product_id) AS r
+        ON r.product_id = p.id
+) AS counted
+WHERE available < minimum
+ORDER BY sku;
```

[`tests/test_access.py`](../../../practice/m09/low-stock-report/answer/tests/test_access.py)

```diff
@@ -39,5 +39,5 @@
             assert {"401", "503"} <= set(operation["responses"])
             closed += 1
-    assert closed == 12
+    assert closed == 14
 
 
```

[`tests/test_low_stock.py`](../../../practice/m09/low-stock-report/answer/tests/test_low_stock.py)

```python
"""What to buy, compared with the table that was filled in by hand."""
from pathlib import Path

import pytest
from sqlalchemy import text

QUERY = (Path(__file__).resolve().parents[1] / "queries/what-to-buy.sql").read_text(encoding="utf-8")
PRODUCTS = {
    # product: units in North, units in South, set aside and still open, set aside and released, minimum
    "PLUG-3": (4, 3, [2], [], 10),
    "FUSE-16": (0, 0, [], [], 6),
    "TAPE-5": (8, 0, [2, 1], [3], 5),
    "BULB-9": (10, 0, [4], [], 0),
    "CLAMP-2": (5, 5, [1, 2], [], 8),
}
# product, available, minimum, missing
BY_HAND = [("CLAMP-2", 7, 8, 1), ("FUSE-16", 0, 6, 6), ("PLUG-3", 5, 10, 5)]


@pytest.fixture
def shelves(shop):
    for sku, (north, south, kept, released, minimum) in PRODUCTS.items():
        assert shop.post("/products", json={"sku": sku, "name": "Product " + sku}).status_code == 201
        for warehouse, units in (("NORTH", north), ("SOUTH", south)):
            if units:
                shop.post("/movements", json={"sku": sku, "warehouse": warehouse, "reason": "purchase", "quantity": units})
        for units in kept + released:
            body = {"sku": sku, "warehouse": "NORTH", "quantity": units, "reference": "ORDER-7"}
            number = shop.post("/reservations", json=body).json()["id"]
            if units in released:
                shop.post(f"/reservations/{number}/release")
        assert shop.put(f"/products/{sku}/minimum", json={"minimum": minimum}).status_code == 200
    return shop


def report(shop, **parameters):
    items = shop.get("/reports/low-stock", params=parameters).json()["items"]
    return [(one["sku"], one["available"], one["minimum"], one["missing"]) for one in items]


def test_the_report_agrees_with_the_table_by_hand(shelves):
    assert report(shelves) == BY_HAND


def test_the_query_agrees_with_the_table_by_hand(shelves, session):
    session.rollback()
    assert [tuple(row) for row in session.execute(text(QUERY))] == BY_HAND


def test_buying_what_is_missing_empties_the_report(shelves):
    for sku, _, _, missing in BY_HAND:
        body = {"sku": sku, "warehouse": "SOUTH", "reason": "purchase", "quantity": missing}
        assert shelves.post("/movements", json=body).status_code == 201
    assert report(shelves) == []


def test_only_a_manager_changes_the_minimum(shelves, as_seller):
    response = shelves.put("/products/PLUG-3/minimum", json={"minimum": 0}, headers=as_seller)
    assert response.status_code == 403 and report(shelves) == BY_HAND


@pytest.mark.parametrize(("path", "minimum", "status"), [
    ("/products/PLUG-3/minimum", -1, 422), ("/products/PLUG-3/minimum", "5", 422), ("/products/NOTHING/minimum", 5, 404)])
def test_a_minimum_that_makes_no_sense(shelves, path, minimum, status):
    assert shelves.put(path, json={"minimum": minimum}).status_code == status
```

## Verificação

Executado no Linux com PostgreSQL 17 em Docker. Primeiro a consulta do colega e depois a consertada, com os mesmos cinco produtos:

```text
sku     available  minimum  missing
PLUG-3  3          10       7
(1 rows)
sku      available  minimum  missing
CLAMP-2  7          8        1
FUSE-16  0          6        6
PLUG-3   5          10       5
(3 rows)
```

Cada número errado tem uma explicação. `PLUG-3` tem dois saldos e uma reserva, então a junção tem duas linhas, e as 2 separadas são descontadas duas vezes: 7 menos 4. `CLAMP-2` tem dois saldos e duas reservas, então são quatro linhas, com 20 unidades menos 6, e ele some porque 14 parece suficiente. `FUSE-16` não tem saldo, e o `JOIN` o descarta.

O verificador, o contrato e a suíte inteira:

```text
m09/low-stock-report: 0 problem(s).
0 breaking change(s).
211 passed in 17.53s
```

## Decisões

- **Cada tabela é somada sozinha.** `sum(DISTINCT ...)` parece um atalho, e dá um resultado errado assim que duas reservas têm a mesma quantidade. Duas somas que nunca se encontram não conseguem multiplicar uma à outra.
- **Uma definição de "disponível" em Python.** `product_units` agora serve à lista e ao relatório. Se a definição mudar, por exemplo com reservas que expiram, os dois mudam juntos. O arquivo SQL mantém a dele, porque existe para discordar quando um dos dois está errado.
- **0 no lugar de `NULL`.** Um mínimo vazio diria "ninguém decidiu", o que é uma diferença real. A Marina não precisa dela: nos dois casos ela não vê aviso. Com 0, nenhuma consulta precisa de um caso especial.
- **`PUT` no mínimo, e não uma mudança do produto.** É um valor que é substituído, e enviá-lo duas vezes não faz mal. A permissão também é simples de dizer: só um gerente.
- **O valor padrão fica na tabela.** Sem ele, a versão 1.0 não conseguiria cadastrar um produto depois da migração, e o caminho de volta estaria fechado.

## O que ficou de fora

Um mínimo por depósito, um histórico de quem mudou o mínimo, as unidades já pedidas a um fornecedor e a mensagem que chega sozinha na segunda-feira. O terceiro é o mais importante: enquanto ele não existe, quem comprou na segunda vê a mesma linha na terça e pode comprar de novo. Escreva isso ao lado do relatório.

Também não há índice. O relatório lê todos os produtos, e uma loja tem alguns milhares. Meça antes de criar um, como em [Índices com evidência](../../../modules/m03/indexes-with-evidence/README.pt-BR.md).

## Extensões

1. Pergunte a ela com dois exemplos: 90 de 100 tomadas, ou 0 de 5 lâmpadas? O maior `missing` põe as tomadas primeiro, com 10 faltando, e a maioria das pessoas diria lâmpadas. Então ordene pela parte que falta. A página passa a precisar de dois valores para continuar, essa parte e o `sku`, porque vários produtos têm a mesma parte. Um `after` simples com um código repetiria ou perderia linhas.
2. É uma transferência, e não uma compra. Ela precisa de um mínimo para cada produto em cada depósito, em uma tabela com as duas chaves, e de um segundo relatório: "mova antes de comprar". Não ponha as duas perguntas em uma lista só, porque quem compra e quem dirige o caminhão fazem coisas diferentes.
3. Some as vendas de 30 dias, divida por 30 e multiplique pelos dias que uma entrega demora. O número mente quando o produto ficou uma semana sem unidades, porque ninguém pôde comprá-lo, em uma época como dezembro e depois de um pedido enorme. Mostre-o como sugestão, ao lado dos dias sem unidades, e deixe a Marina decidir.

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para o projeto](../README.pt-BR.md)
