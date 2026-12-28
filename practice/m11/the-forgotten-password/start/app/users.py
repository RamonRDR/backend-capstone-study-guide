# This file has defects on purpose. It belongs to a challenge.
"""Add or disable a person, or give a new password. There is no route for this, so that nobody can do it from the network.

    python -m app.users add bruno seller
    python -m app.users disable bruno
    python -m app.users password bruno
"""
import argparse
import getpass
import re
import sys

from sqlalchemy import Engine, delete, update
from sqlalchemy.dialects.postgresql import insert

from app.access import hash_password
from app.database import build_engine, transaction
from app.models import Token, User
from app.rules import LONGEST_NAME, MANAGER, SELLER, USERNAME
from app.settings import load_settings

SHORTEST = 12


def add(engine: Engine, username: str, role: str, password: str) -> None:
    if len(username) > LONGEST_NAME or not re.fullmatch(USERNAME, username):
        raise SystemExit(f"A name has small letters and numbers, with . or - between them, up to {LONGEST_NAME}.")
    if len(password) < SHORTEST:
        raise SystemExit(f"The password needs at least {SHORTEST} characters.")
    with transaction(engine) as session:
        new = insert(User).values(username=username, role=role, password=hash_password(password)).on_conflict_do_nothing()
        if session.scalar(new.returning(User.id)) is None:
            raise SystemExit(f"There is already a user {username}.")


def disable(engine: Engine, username: str) -> None:
    """The row stays, because the history points to it. The open tokens stop at once."""
    with transaction(engine) as session:
        found = session.scalar(update(User).where(User.username == username).values(active=False).returning(User.id))
        if found is None:
            raise SystemExit(f"There is no user {username}.")
        session.execute(delete(Token).where(Token.user_id == found))


def change_password(engine: Engine, username: str, password: str) -> None:
    """Whoever forgot the password can enter again."""
    with transaction(engine) as session:
        session.execute(update(User).where(User.username == username).values(password=hash_password(password), active=True))


def main() -> None:
    parser = argparse.ArgumentParser(description="Add or disable a person, or give a new password.")
    commands = parser.add_subparsers(dest="command", required=True)
    adding = commands.add_parser("add")
    adding.add_argument("username")
    adding.add_argument("role", choices=[SELLER, MANAGER])
    commands.add_parser("disable").add_argument("username")
    commands.add_parser("password").add_argument("username")
    options = parser.parse_args()
    engine = build_engine(load_settings().database_url)
    if options.command == "disable":
        disable(engine, options.username)
    else:
        # Never as an argument: the terminal keeps a history, and other programs can see the arguments.
        password = getpass.getpass() if sys.stdin.isatty() else sys.stdin.readline().rstrip("\r\n")
        if options.command == "add":
            add(engine, options.username, options.role, password)
        else:
            change_password(engine, options.username, password)
    engine.dispose()
    print("Done.")


if __name__ == "__main__":
    main()
