"""Run SQL in the database of STOCKHOUSE_DATABASE_URL, with or without psql installed.

    python tools/sql.py queries/where-is-everything.sql
    python tools/sql.py "SELECT count(*) FROM movements"
"""
import sys
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.settings import load_settings  # noqa: E402


def show(names: list[str], rows: list[tuple]) -> None:
    table = [names] + [["" if value is None else str(value) for value in row] for row in rows]
    widths = [max(len(line[column]) for line in table) for column in range(len(names))]
    for line in table:
        print("  ".join(value.ljust(width) for value, width in zip(line, widths)).rstrip())
    print(f"({len(rows)} rows)")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    text = sys.argv[1]
    if text.endswith(".sql"):
        text = Path(text).read_text(encoding="utf-8")
    address = load_settings().database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    try:
        with psycopg.connect(address, connect_timeout=3) as connection:
            cursor = connection.execute(text)
            while True:
                if cursor.description:
                    show([column.name for column in cursor.description], cursor.fetchall())
                else:
                    print(cursor.statusmessage)
                if not cursor.nextset():
                    break
    except psycopg.Error as error:
        raise SystemExit(f"error: {error}") from None


if __name__ == "__main__":
    main()
