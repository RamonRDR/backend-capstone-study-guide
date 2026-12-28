"""Create the two files that compose.shop.yaml reads, with a new random password. They never enter Git.

    python tools/new_secrets.py
"""
import secrets
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "secrets"


def main() -> None:
    if FOLDER.exists():
        # The database keeps the password of its first start, so a new file would only lock the service out.
        raise SystemExit("The folder secrets already exists. Nothing was changed.")
    FOLDER.mkdir()
    password = secrets.token_urlsafe(24)
    # No line break at the end, so that both files carry exactly the same password.
    (FOLDER / "database_password").write_text(password, encoding="ascii")
    (FOLDER / "database_url").write_text(f"postgresql+psycopg://stockhouse:{password}@database:5432/stockhouse", encoding="ascii")
    print("Created secrets/database_password and secrets/database_url.")


if __name__ == "__main__":
    main()
