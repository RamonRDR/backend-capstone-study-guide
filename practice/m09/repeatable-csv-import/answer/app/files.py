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
