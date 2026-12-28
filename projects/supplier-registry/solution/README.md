# Supplier Registry: solution

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Files

Suppliers live beside products and warehouses in `app/catalog.py`, because the three are the same kind of thing: a code that never repeats, and a name. One changed file is not below: `contract.json` is generated, and its difference has more than 600 lines. After you copy the others, run `python tools/contract.py save`. The new lines of the three documents are not shown either: write them with your own words.

[`app/catalog.py`](../../../practice/m09/supplier-registry/answer/app/catalog.py)

```diff
@@ -1,3 +1,3 @@
-"""Products and warehouses: record them, find them and list them."""
+"""Products, warehouses and suppliers: record them, find them and list them."""
 from sqlalchemy import Engine, func, select
 from sqlalchemy.dialects.postgresql import insert
@@ -5,5 +5,5 @@
 
 from app.database import transaction
-from app.models import Balance, Movement, Product, Reservation, User, Warehouse
+from app.models import Balance, Movement, Product, Reservation, Supplier, User, Warehouse
 from app.rules import MANAGER, OPEN, AlreadyExists, NotFound
 
@@ -40,4 +40,20 @@
 
 
+def add_supplier(engine: Engine, code: str, name: str, email: str) -> dict:
+    with transaction(engine) as session:
+        new = insert(Supplier).values(code=code, name=name, email=email).on_conflict_do_nothing(index_elements=["code"])
+        if session.scalar(new.returning(Supplier.id)) is None:
+            raise AlreadyExists(f"There is already a supplier {code}.")
+    return {"code": code, "name": name, "email": email}
+
+
+def find_supplier(engine: Engine, code: str) -> dict:
+    with transaction(engine) as session:
+        found = session.execute(select(Supplier.code, Supplier.name, Supplier.email).where(Supplier.code == code)).one_or_none()
+    if found is None:
+        raise NotFound(f"There is no supplier {code}.")
+    return dict(found._mapping)
+
+
 def page(rows: list, limit: int, position: str) -> dict:
     """Read one row more than asked: when it exists, there is a next page."""
@@ -57,4 +73,12 @@
     with transaction(engine) as session:
         return page(session.execute(query.order_by(Product.sku).limit(limit + 1)).all(), limit, "sku")
+
+
+def list_suppliers(engine: Engine, after: str | None, limit: int) -> dict:
+    query = select(Supplier.code, Supplier.name, Supplier.email)
+    if after is not None:
+        query = query.where(Supplier.code > after)
+    with transaction(engine) as session:
+        return page(session.execute(query.order_by(Supplier.code).limit(limit + 1)).all(), limit, "code")
 
 
```

[`app/models.py`](../../../practice/m09/supplier-registry/answer/app/models.py)

```diff
@@ -54,4 +54,15 @@
     code: Mapped[str] = mapped_column(String(20), unique=True)
     name: Mapped[str] = mapped_column(String(200))
+
+
+class Supplier(Base):
+    """Who sells to Lumen. Two suppliers may share an e-mail, so only the code is unique."""
+    __tablename__ = "suppliers"
+    __table_args__ = (CheckConstraint("code ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name="code_format"),)
+
+    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
+    code: Mapped[str] = mapped_column(String(20), unique=True)
+    name: Mapped[str] = mapped_column(String(200))
+    email: Mapped[str] = mapped_column(String(254))
 
 
```

[`app/routes.py`](../../../practice/m09/supplier-registry/answer/app/routes.py)

```diff
@@ -53,4 +53,5 @@
 Number = Annotated[int, Path(alias="id", ge=1, le=LAST_ID)]
 SkuInPath = Annotated[schemas.Sku, Path()]
+CodeInPath = Annotated[schemas.Code, Path()]
 MANAGERS = [Depends(only_a_manager)]
 public = APIRouter()
@@ -79,4 +80,21 @@
 def add_warehouse(body: schemas.NewWarehouse, database: Database) -> dict:
     return catalog.add_warehouse(database, **body.model_dump())
+
+
+@private.post("/suppliers", status_code=201, response_model=schemas.Supplier, responses=refusals(403, 409, 422),
+              dependencies=MANAGERS)
+def add_supplier(body: schemas.NewSupplier, database: Database) -> dict:
+    return catalog.add_supplier(database, **body.model_dump())
+
+
+@private.get("/suppliers", response_model=schemas.SupplierPage, responses=refusals(422))
+def list_suppliers(database: Database, after: schemas.Code | None = None, limit: Limit = 50) -> dict:
+    """In the order of the codes. Send the value of "next" as "after" to receive the next page."""
+    return catalog.list_suppliers(database, after, limit)
+
+
+@private.get("/suppliers/{code}", response_model=schemas.Supplier, responses=refusals(404, 422))
+def find_supplier(code: CodeInPath, database: Database) -> dict:
+    return catalog.find_supplier(database, code)
 
 
```

[`app/schemas.py`](../../../practice/m09/supplier-registry/answer/app/schemas.py)

```diff
@@ -14,4 +14,6 @@
 Code = Annotated[str, Field(max_length=20, pattern=CODE, examples=["NORTH"])]
 Name = Annotated[str, Field(max_length=200, pattern=TEXT)]
+# One @ with something on each side. Only a message that arrives proves that an address exists.
+Email = Annotated[str, Field(max_length=254, pattern=r"^[^@\s\x00-\x1f\x7f]+@[^@\s\x00-\x1f\x7f]+$", examples=["orders@brightco.example"])]
 Units = Annotated[int, Field(le=MOST, description="At least 1.")]
 Reference = Annotated[str, Field(max_length=40, pattern=TEXT, description="The number of an order, never the name of a person.")]
@@ -52,4 +54,21 @@
     code: str
     name: str
+
+
+class NewSupplier(Body):
+    code: Code
+    name: Name
+    email: Email
+
+
+class Supplier(BaseModel):
+    code: str
+    name: str
+    email: str
+
+
+class SupplierPage(BaseModel):
+    items: list[Supplier]
+    next: str | None
 
 
```

[`migrations/versions/0005_suppliers.py`](../../../practice/m09/supplier-registry/answer/migrations/versions/0005_suppliers.py)

```python
"""suppliers"""
import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "suppliers",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("code", sa.String(20), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.PrimaryKeyConstraint("id", name="suppliers_pk"),
        sa.UniqueConstraint("code", name="suppliers_code_unique"),
        sa.CheckConstraint("code ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name=op.f("suppliers_code_format")),
    )


def downgrade() -> None:
    """It deletes the suppliers. With real data, keep a copy first."""
    op.drop_table("suppliers")
```

[`tests/test_access.py`](../../../practice/m09/supplier-registry/answer/tests/test_access.py)

```diff
@@ -39,5 +39,5 @@
             assert {"401", "503"} <= set(operation["responses"])
             closed += 1
-    assert closed == 12
+    assert closed == 15
 
 
```

[`tests/test_suppliers.py`](../../../practice/m09/supplier-registry/answer/tests/test_suppliers.py)

```diff
@@ -1,4 +1,12 @@
-"""Your tests of the suppliers. Most of them are missing on purpose: write them before the code that they need."""
+"""The suppliers, from the API to the table."""
+import pytest
+from sqlalchemy import text
+from sqlalchemy.exc import IntegrityError
+
 BRIGHT = {"code": "BRIGHT-CO", "name": "Bright and Company", "email": "orders@brightco.example"}
+
+
+def refusal(response):
+    return response.status_code, response.json()["type"].removeprefix("/problems/")
 
 
@@ -6,2 +14,48 @@
     response = shop.post("/suppliers", json=BRIGHT)
     assert (response.status_code, response.json()) == (201, BRIGHT)
+    assert shop.get("/suppliers/BRIGHT-CO").json() == BRIGHT
+
+
+def test_a_seller_reads_and_does_not_add(shop, as_seller):
+    assert refusal(shop.post("/suppliers", json=BRIGHT, headers=as_seller)) == (403, "not-allowed")
+    shop.post("/suppliers", json=BRIGHT)
+    assert shop.get("/suppliers/BRIGHT-CO", headers=as_seller).status_code == 200
+    assert shop.get("/suppliers", headers=as_seller).json() == {"items": [BRIGHT], "next": None}
+
+
+def test_a_repeated_code_is_refused_and_changes_nothing(shop):
+    shop.post("/suppliers", json=BRIGHT)
+    assert refusal(shop.post("/suppliers", json=BRIGHT | {"name": "Another"})) == (409, "already-exists")
+    assert shop.get("/suppliers/BRIGHT-CO").json() == BRIGHT
+
+
+@pytest.mark.parametrize(("change", "field"), [
+    ({"code": "bright"}, "code"), ({"code": "A" * 21}, "code"), ({"name": ""}, "name"), ({"phone": "555"}, "phone"),
+    ({"email": "orders"}, "email"), ({"email": "a@b@c"}, "email"), ({"email": "or ders@brightco.example"}, "email")])
+def test_a_wrong_field_is_named(shop, change, field):
+    response = shop.post("/suppliers", json=BRIGHT | change)
+    assert refusal(response) == (422, "invalid-request")
+    assert [one["field"] for one in response.json()["errors"]] == [field]
+
+
+@pytest.mark.parametrize("limit", [1, 2, 3, 4])
+def test_the_pages_give_each_supplier_once(shop, limit):
+    for code in ("C-3", "A-1", "B-2"):
+        shop.post("/suppliers", json=BRIGHT | {"code": code})
+    seen, after = [], {}
+    for _ in range(4):
+        answer = shop.get("/suppliers", params={"limit": limit} | after).json()
+        seen += [one["code"] for one in answer["items"]]
+        if answer["next"] is None:
+            break
+        after = {"after": answer["next"]}
+    assert answer["next"] is None and seen == ["A-1", "B-2", "C-3"]
+
+
+def test_an_unknown_supplier(shop):
+    assert refusal(shop.get("/suppliers/NOBODY")) == (404, "not-found")
+
+
+def test_the_table_also_protects_the_code(session):
+    with pytest.raises(IntegrityError, match="suppliers_code_format"):
+        session.execute(text("INSERT INTO suppliers (code, name, email) VALUES ('bright co', 'x', 'a@b')"))
```

## Verification

Run on Linux with PostgreSQL 17 in Docker. The checker, the contract and the whole suite with these files:

```text
m09/supplier-registry: 0 problem(s).
0 breaking change(s).
220 passed in 16.18s
```

With the same code and only the test of the start, the checker accepts the service and refuses the tests:

```text
- your tests do not notice: the next page never comes
- your tests do not notice: a seller counts as a manager
- your tests do not notice: an unknown field is ignored
m09/supplier-registry: 3 problem(s).
```

By hand, with `call.py`, first as Marina and then as Ana:

```text
python call.py marina POST /suppliers code=BRIGHT-CO "name=Bright and Company" email=orders@brightco.example
201 {"code":"BRIGHT-CO","name":"Bright and Company","email":"orders@brightco.example"}
python call.py marina POST /suppliers code=BRIGHT-CO "name=Another" email=another@brightco.example
409 {"type":"/problems/already-exists","title":"It already exists","status":409,"detail":"There is already a supplier BRIGHT-CO."}
python call.py ana POST /suppliers code=WIRES "name=Wires" email=sales@wires.example
403 {"type":"/problems/not-allowed","title":"Not allowed","status":403,"detail":"Only a manager may do this."}
python call.py ana GET /suppliers
200 {"items":[{"code":"BRIGHT-CO","name":"Bright and Company","email":"orders@brightco.example"}],"next":null}
```

## Decisions

- **Only the code is unique.** A unique e-mail looks natural, and the last sentence of Marina forbids it. A constraint based on a guess would appear months later, as a refusal that nobody understands.
- **Insert first, and let the database answer.** `ON CONFLICT DO NOTHING` makes the second request wait for the first one and then return no line, which becomes a 409. Searching for the code first works in every test with one request, and answers 500 when two arrive together.
- **A loose rule for the e-mail.** A long pattern refuses valid addresses and still accepts ones that do not exist. The short one catches a forgotten `@` and a pasted space. Only a message that arrives proves the rest. A library was the other option, and it is one more dependency for one field.
- **The format of the code is also in the table, and the one of the e-mail is not.** The code is the name that other tables and people will use, so it can never be wrong. The rule of the e-mail may change, and changing it should not need a migration.
- **The routes go in the private router.** It asks for a token by itself, so only the rule of the manager had to be added.

## What was left out

Changing or removing a supplier, the phone, the products of each one and the orders. Marina asked for a list to find an e-mail. Say it to her before the delivery, not after: today a wrong e-mail can only be corrected with SQL, so the first extension is the most probable next request.

Another accepted limit: a seller sees the e-mail of everyone. Marina allowed it. If a supplier is one person who works alone, the e-mail is personal data, and the question deserves to be asked again.

## Extensions

1. `PATCH /suppliers/{code}` with the optional fields `name` and `email`, only for managers. The `code` stays out of the body, because it never changes. Overwriting loses who changed it and what the address was, and a false e-mail in an order is a known fraud. A small table with the old value, the person and the moment costs little. At least tell Marina that the history does not exist.
2. A table `product_suppliers` with `product_id` and `supplier_id`, and the primary key on both. A column `supplier_id` in `products` would allow only one. Ask whether one of them is the preferred one before you add a column for it: if so, a partial unique index allows one preferred supplier for each product.
3. In practice, yes. The part after the `@` never depends on capital letters. The part before it could, by the [standard](https://www.rfc-editor.org/rfc/rfc5321#section-2.4), and almost no server does that. Save what the person typed, because the service only shows it. If one day an e-mail must be compared, as in a login, compare in small letters.

---

[Guide](../../../README.md) · [Back to the project](../README.md)
