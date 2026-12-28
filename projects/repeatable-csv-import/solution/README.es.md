# Repeatable CSV Import: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

`app/files.py` conoce el formato de una línea y no las existencias. `import_movement` en `app/stock.py` conoce una línea y no el archivo. La ruta los une. `contract.json` se genera y no aparece aquí: ejecuta `python tools/contract.py save`.

[`app/errors.py`](../../../practice/m09/repeatable-csv-import/answer/app/errors.py)

```diff
@@ -18,4 +18,5 @@
     rules.NotEnoughUnits: ("not-enough-units", 409, "Not enough units"),
     rules.ReservationClosed: ("reservation-closed", 409, "The reservation is closed"),
+    rules.TooLarge: ("too-large", 413, "The body is too large"),
     rules.KeyReused: ("key-reused", 422, "The key belongs to another request"),
 }
@@ -25,4 +26,9 @@
     return JSONResponse({"type": "/problems/" + name, "title": title, "status": status, "detail": detail, **extra},
                         status, media_type="application/problem+json")
+
+
+def problem_type(error: rules.Refusal) -> str:
+    """The same name that the client would receive if this were the only thing in the request."""
+    return "/problems/" + PROBLEMS[type(error)][0]
 
 
```

[`app/files.py`](../../../practice/m09/repeatable-csv-import/answer/app/files.py)

```python
"""Read a CSV of movements. This file knows the shape of a line, and nothing about the stock."""
import csv
import re
from typing import NamedTuple

from pydantic import ValidationError

from app import rules, schemas

COLUMNS = ["reference", "sku", "warehouse", "reason", "quantity"]
MOST_LINES = 500
NUMBER = re.compile(r"-?[0-9]{1,7}")  # int() also accepts "1_000", " 5" and digits of other alphabets


class Line(NamedTuple):
    number: int  # as an editor shows it: the header is line 1
    reference: str
    movement: dict | None
    refusal: rules.Refusal | None


def read_line(number: int, text: str) -> Line:
    try:
        values = next(csv.reader([text], strict=True))
    except csv.Error:
        values = []
    if len(values) != len(COLUMNS):
        return Line(number, "", None, rules.InvalidRequest("line", f"The line must have {len(COLUMNS)} columns."))
    fields = dict(zip(COLUMNS, values))
    if NUMBER.fullmatch(fields["quantity"]):
        fields["quantity"] = int(fields["quantity"])
    try:
        movement = schemas.ImportedMovement(**fields).model_dump()
    except ValidationError as error:
        first = error.errors()[0]
        return Line(number, values[0][:40], None, rules.InvalidRequest(first["loc"][0], f"{first['loc'][0]}: {first['msg']}"))
    return Line(number, movement.pop("reference"), movement, None)


def read_file(content: bytes) -> list[Line]:
    """Refuse a file that is not what we expect, before anything is recorded. A wrong line refuses only itself."""
    try:
        text = content.decode("utf-8-sig")  # Excel writes an invisible mark at the beginning
    except UnicodeDecodeError:
        raise rules.InvalidRequest("file", "The file must be in UTF-8.") from None
    # No value may have a line break, so each line is read alone. A forgotten quote then never swallows the next lines.
    header, *lines = text.replace("\r\n", "\n").split("\n")
    if header != ",".join(COLUMNS):
        raise rules.InvalidRequest("file", "The first line must be: " + ",".join(COLUMNS))
    filled = [(number, line) for number, line in enumerate(lines, 2) if line]
    if len(filled) > MOST_LINES:
        raise rules.TooLarge(f"The limit is {MOST_LINES} lines. Divide the file.")
    return [read_line(number, line) for number, line in filled]
```

[`app/limits.py`](../../../practice/m09/repeatable-csv-import/answer/app/limits.py)

```diff
@@ -5,4 +5,5 @@
 
 LARGEST = 16 * 1024
+LARGEST_FILE = 256 * 1024  # only for the operation that receives a file
 
 
@@ -15,7 +16,8 @@
         if scope["type"] == "http":
             headers = dict(scope["headers"])
+            limit = LARGEST_FILE if scope["path"] == "/imports" else LARGEST
             if b"transfer-encoding" in headers:
                 refusal = problem("length-required", 411, "The size is missing", "Send the header Content-Length.")
-            elif int(headers.get(b"content-length", b"0")) > LARGEST:
-                refusal = problem("too-large", 413, "The body is too large", f"The limit is {LARGEST} bytes.")
+            elif int(headers.get(b"content-length", b"0")) > limit:
+                refusal = problem("too-large", 413, "The body is too large", f"The limit is {limit} bytes.")
         await (refusal or self.app)(scope, receive, send)
```

[`app/models.py`](../../../practice/m09/repeatable-csv-import/answer/app/models.py)

```diff
@@ -105,4 +105,13 @@
 
 
+class ImportedLine(Base):
+    """One line of a file that was already recorded. It is never deleted: the same file may come back months later."""
+    __tablename__ = "imported_lines"
+
+    reference: Mapped[str] = mapped_column(String(40), primary_key=True)
+    content: Mapped[list[Any]] = mapped_column(JSONB)
+    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
+
+
 class RequestKey(Base):
     """A request that was already done, with its answer, so that a repetition changes nothing."""
```

[`app/routes.py`](../../../practice/m09/repeatable-csv-import/answer/app/routes.py)

```diff
@@ -2,12 +2,13 @@
 from typing import Annotated, Any
 
-from fastapi import APIRouter, Depends, Header, Path, Query, Request
+from fastapi import APIRouter, Body, Depends, Header, Path, Query, Request
 from fastapi.security import HTTPBearer
 
-from app import access, catalog, rules, schemas, stock
+from app import access, catalog, files, rules, schemas, stock
+from app.errors import problem_type
 
 DESCRIPTIONS = {401: "The token is missing, wrong or old", 403: "This person may not do it",
                 404: "A code or a number does not exist", 409: "It does not fit the state of the stock now",
-                422: "The request is not valid", 503: "The database does not answer"}
+                413: "The file is too large", 422: "The request is not valid", 503: "The database does not answer"}
 
 
@@ -105,4 +106,20 @@
 
 
+@private.post("/imports", response_model=schemas.ImportReport, responses=refusals(413, 422))
+def import_movements(content: Annotated[bytes, Body(media_type="text/csv")], database: Database, person: Someone) -> dict:
+    """Send a CSV file, and send it again as often as you like. Each line is recorded once, or refused with its reason."""
+    accepted, repeated, refused = 0, 0, []
+    for line in files.read_file(content):
+        try:
+            if line.refusal:
+                raise line.refusal
+            recorded = stock.import_movement(database, person, line.reference, **line.movement)
+        except rules.Refusal as refusal:
+            refused.append({"line": line.number, "reference": line.reference, "type": problem_type(refusal), "detail": refusal.detail})
+        else:
+            accepted, repeated = accepted + recorded, repeated + (not recorded)
+    return {"accepted": accepted, "repeated": repeated, "refused": refused}
+
+
 @private.post("/transfers", status_code=201, response_model=schemas.RecordedTransfer, responses=refusals(404, 409, 422))
 def transfer(body: schemas.NewTransfer, database: Database, person: Someone, key: Key = None) -> dict:
```

[`app/rules.py`](../../../practice/m09/repeatable-csv-import/answer/app/rules.py)

```diff
@@ -40,4 +40,8 @@
 
 class KeyReused(Refusal):
+    pass
+
+
+class TooLarge(Refusal):
     pass
 
```

[`app/schemas.py`](../../../practice/m09/repeatable-csv-import/answer/app/schemas.py)

```diff
@@ -59,4 +59,22 @@
     reason: Literal["purchase", "sale", "correction"]
     quantity: Annotated[int, Field(ge=-MOST, le=MOST, description="At least 1. Only a correction may be negative, when units are missing.")]
+
+
+class ImportedMovement(NewMovement):
+    """One line of a file. The reference is chosen by whoever writes the file, and never repeats."""
+    reference: Reference
+
+
+class RefusedLine(BaseModel):
+    line: Annotated[int, Field(description="As an editor shows it: the header is line 1.")]
+    reference: str
+    type: str
+    detail: str
+
+
+class ImportReport(BaseModel):
+    accepted: Annotated[int, Field(description="Recorded now.")]
+    repeated: Annotated[int, Field(description="Already recorded by an earlier file, and not again.")]
+    refused: list[RefusedLine]
 
 
```

[`app/stock.py`](../../../practice/m09/repeatable-csv-import/answer/app/stock.py)

```diff
@@ -10,5 +10,5 @@
 from app.catalog import product_id, warehouse_id
 from app.database import transaction
-from app.models import Balance, Movement, Product, RequestKey, Reservation, Warehouse
+from app.models import Balance, ImportedLine, Movement, Product, RequestKey, Reservation, Warehouse
 
 
@@ -66,4 +66,22 @@
     with transaction(engine) as session:
         return once(session, key, {"by": person.id, "movement": [sku, warehouse, reason, quantity]}, work)
+
+
+def import_movement(engine: Engine, person: Person, reference: str, sku: str, warehouse: str, reason: str, quantity: int) -> bool:
+    """Record one line of a file, in a transaction of its own. Return False when an earlier file already recorded it.
+
+    The reference enters first, so the same line in two files at once waits here. A refused line leaves no reference
+    behind: it can be corrected and sent again.
+    """
+    rules.check_reason(person.role, reason)
+    change, content = rules.change_for(reason, quantity), [sku, warehouse, reason, quantity]
+    with transaction(engine) as session:
+        new = insert(ImportedLine).values(reference=reference, content=content).on_conflict_do_nothing()
+        if session.scalar(new.returning(ImportedLine.reference)) is None:
+            if session.scalar(select(ImportedLine.content).filter_by(reference=reference)) != content:
+                raise rules.KeyReused(f"The reference {reference} was already recorded with other values.")
+            return False
+        change_balance(session, person, sku, warehouse, change, reason)
+        return True
 
 
```

[`migrations/versions/0005_imported_lines.py`](../../../practice/m09/repeatable-csv-import/answer/migrations/versions/0005_imported_lines.py)

```python
"""the lines of files that were already recorded"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "imported_lines",
        sa.Column("reference", sa.String(40), nullable=False),
        sa.Column("content", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("reference", name="imported_lines_pk"),
    )


def downgrade() -> None:
    """It forgets which lines were recorded: after it, an old file sent again would be recorded twice."""
    op.drop_table("imported_lines")
```

[`tests/test_access.py`](../../../practice/m09/repeatable-csv-import/answer/tests/test_access.py)

```diff
@@ -39,5 +39,5 @@
             assert {"401", "503"} <= set(operation["responses"])
             closed += 1
-    assert closed == 12
+    assert closed == 13
 
 
```

[`tests/test_imports.py`](../../../practice/m09/repeatable-csv-import/answer/tests/test_imports.py)

```python
"""The import of a file, sent once, again and with mistakes."""
import pytest

HEADER = "reference,sku,warehouse,reason,quantity"
GOOD = ["P-1,SWITCH-1,NORTH,purchase,10", "P-2,SWITCH-1,NORTH,sale,4"]


def send(shop, *lines, headers=None, header=HEADER):
    content = "\n".join([header, *lines, ""]).encode()
    return shop.post("/imports", content=content, headers={"Content-Type": "text/csv"} | (headers or {}))


def switches(shop):
    return shop.get("/products/SWITCH-1/balances").json()["balances"][0]["quantity"]


def test_the_same_file_changes_the_stock_once(shop):
    assert send(shop, *GOOD).json() == {"accepted": 2, "repeated": 0, "refused": []}
    assert send(shop, *GOOD).json() == {"accepted": 0, "repeated": 2, "refused": []}
    assert switches(shop) == 6


def test_a_wrong_line_does_not_stop_the_others_and_can_be_corrected(shop):
    report = send(shop, "P-0,SWITCH-1,NORTH,sale,1", *GOOD).json()
    assert (report["accepted"], [(one["line"], one["type"]) for one in report["refused"]]) == (2, [(2, "/problems/not-enough-units")])
    assert send(shop, "P-0,SWITCH-1,NORTH,sale,1", *GOOD).json() == {"accepted": 1, "repeated": 2, "refused": []}


def test_a_reference_keeps_its_first_values(shop):
    send(shop, *GOOD)
    report = send(shop, "P-1,SWITCH-1,NORTH,purchase,99").json()
    assert report["refused"][0]["type"] == "/problems/key-reused" and switches(shop) == 6


@pytest.mark.parametrize("quantity", ["1_000", " 5", "5.0", "", "+5", "\u0665"])
def test_a_quantity_is_only_digits(shop, quantity):
    refused, = send(shop, f"P-1,SWITCH-1,NORTH,purchase,{quantity}").json()["refused"]
    assert refused["detail"].startswith("quantity") and switches(shop) == 0


def test_a_forgotten_quote_refuses_only_its_line(shop):
    report = send(shop, '"P-0,SWITCH-1,NORTH,purchase,1', *GOOD).json()
    assert report["accepted"] == 2 and [one["line"] for one in report["refused"]] == [2]


def test_a_file_that_is_not_ours_records_nothing(shop):
    assert send(shop, *GOOD, header=HEADER.replace(",", ";")).status_code == 422
    assert send(shop, *(f"P-{n},SWITCH-1,NORTH,purchase,1" for n in range(501))).status_code == 413
    assert switches(shop) == 0
```

[`tests/test_layers.py`](../../../practice/m09/repeatable-csv-import/answer/tests/test_layers.py)

```diff
@@ -6,5 +6,5 @@
 
 APP = Path(__file__).resolve().parents[1] / "app"
-WEB = {"fastapi", "starlette", "pydantic", "app.main", "app.routes", "app.errors", "app.schemas", "app.limits"}
+WEB = {"fastapi", "starlette", "pydantic", "app.main", "app.routes", "app.errors", "app.schemas", "app.limits", "app.files"}
 DATABASE = {"sqlalchemy", "psycopg", "app.models"}
 FORBIDDEN = {
@@ -14,4 +14,5 @@
     "schemas.py": DATABASE | {"app.database", "app.stock", "app.catalog"},
     "logs.py": DATABASE | {"app.database", "app.stock", "app.catalog", "app.access"},
+    "files.py": DATABASE | {"app.database", "app.stock", "app.catalog"},
     "limits.py": DATABASE | {"app.database", "app.stock", "app.catalog"},
     "access.py": WEB,
```

## Verificación

Ejecutado en Linux con PostgreSQL 17 en Docker. El archivo del inicio, el mismo archivo con las dos líneas corregidas, y el archivo corregido una vez más:

```text
200 {"accepted":2,"repeated":0,"refused":[{"line":3,"reference":"P-1042","type":"/problems/not-enough-units","detail":"40 units of SWITCH-1 are available in NORTH."},{"line":4,"reference":"P-1043","type":"/problems/invalid-request","detail":"quantity: Input should be a valid integer"}]}
200 {"accepted":2,"repeated":2,"refused":[]}
200 {"accepted":0,"repeated":4,"refused":[]}
```

Nadie tuvo que quitar las líneas buenas del archivo antes de enviarlo otra vez. Un archivo con 500 líneas tardó 4,0 segundos la primera vez y 1,2 segundos la segunda, en esta máquina, con el inicio de sesión incluido. El verificador y la suite:

```text
m09/repeatable-csv-import: 0 problem(s).
0 breaking change(s).
216 passed in 16.31s
```

La prueba de los dos archivos iguales se ejecutó 25 veces seguidas, con el mismo resultado cada vez.

## Decisiones

- **La identidad está en la línea, no en el archivo.** Un hash del archivo solo reconoce un archivo que nadie tocó. Marina corrige tres líneas y lo envía de nuevo, y entonces es un archivo nuevo con 197 líneas viejas.
- **Línea por línea, cada una en su transacción.** Todo o nada es más fácil de explicar, y correcto cuando las líneas solo tienen sentido juntas, como los dos lados de un pago. Aquí cada papel vale por sí solo. Una transacción para 500 líneas también retendría las filas de los saldos durante segundos, con los vendedores esperando. Cuando el trabajo se detiene a la mitad, algunas líneas están registradas, y enviar el archivo otra vez termina el resto. Eso solo funciona gracias a la primera decisión.
- **Una tabla propia, y no `request_keys`.** Las claves de las peticiones pueden borrarse después de unos días, porque nadie repite una petición más tarde. Una hoja de cálculo vuelve después de meses. Las dos tablas se parecen y tienen vidas distintas.
- **Cada línea se lee sola.** El módulo `csv` acepta saltos de línea entre comillas, así que una comilla olvidada uniría el resto del archivo en un solo valor. El informe mostraría una línea rechazada, y otras 150 faltarían sin aviso.
- **Un patrón antes de `int`.** En Python, `int("1_000")` es 1000. Quien lo escribió puede haber querido 1.000 o 1,000. Un rechazo cuesta un minuto, y una compra equivocada de mil lámparas cuesta más.

## Lo que quedó fuera

Cuando la base de datos se detiene a la mitad, la respuesta es el 503 de siempre, con el texto "Nothing was changed". Para esta operación no es cierto: las líneas anteriores al fallo están registradas. El consejo, "try again later", sigue siendo correcto, porque el segundo informe dice `repeated` para ellas. Cambiar el texto solo para esta ruta es un siguiente paso pequeño y bueno.

Los archivos con punto y coma, otras codificaciones, `.xlsx` y la fecha del papel también quedaron fuera. Lo último merece una pregunta: hoy cada línea del lunes tiene la fecha de la importación, así que un informe de ventas por día está mal para esas horas.

## Extensiones

1. `POST /imports?rehearsal=true` hace el mismo trabajo en una transacción, con un savepoint para cada línea, y deshace todo al final. Así las líneas se ven entre sí, y una venta de lo que compró el mismo archivo se acepta. No puede prometer que la importación real dé el mismo informe: un vendedor puede vender las unidades entre las dos. También retiene bloqueos durante todo el ensayo, así que conserva el límite de líneas.
2. El tiempo se rompe primero. A la velocidad medida aquí, 50.000 líneas tardan más de seis minutos, y un cliente o un proxy cierra la conexión antes. Antes de una cola, prueba el camino simple: el cliente divide el archivo, lo que es seguro porque cada línea tiene su identidad. Si no basta, guarda el archivo, responde 202 con la dirección de un informe y deja que un proceso aparte registre las líneas.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)
