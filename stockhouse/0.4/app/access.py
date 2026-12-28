"""Who is calling: passwords, short-lived tokens and people. The rules of the stock do not know this file."""
import hashlib
import hmac
import secrets
from datetime import timedelta
from typing import NamedTuple

from sqlalchemy import Engine, delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.database import transaction
from app.models import Token, User
from app.rules import NotAuthenticated

LIFE = timedelta(hours=1)
# The cost of one guess: 16 MiB of memory and 5 rounds. See docs/decisions/0006.
N, R, P = 2**14, 8, 5


class Person(NamedTuple):
    id: int
    username: str
    role: str


def hash_password(password: str, salt: str | None = None) -> str:
    """Return "salt$hash". The salt is new for each password, so two equal passwords look different."""
    salt = salt or secrets.token_hex(16)
    return salt + "$" + hashlib.scrypt(password.encode(), salt=salt.encode(), n=N, r=R, p=P).hex()


# Compared when the user does not exist, so that the answer takes the same time as a wrong password.
NOBODY = hash_password(secrets.token_hex(16))


def hash_token(token: str) -> str:
    """A token is long and random, so one fast hash is enough. A copy of the table does not open the service."""
    return hashlib.sha256(token.encode()).hexdigest()


def new_token(session: Session, user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    session.execute(insert(Token).values(hash=hash_token(token), user_id=user_id, expires_at=func.now() + LIFE))
    return token


def login(engine: Engine, username: str, password: str) -> dict:
    """Give a token, or one refusal that does not say which part was wrong."""
    with transaction(engine) as session:
        user = session.execute(select(User.id, User.password, User.role).where(User.username == username, User.active)).one_or_none()
    # Outside the transaction, because this is slow on purpose and must not hold a connection.
    saved = user.password if user else NOBODY
    correct = hmac.compare_digest(hash_password(password, saved.partition("$")[0]), saved)
    if user is None or not correct:
        raise NotAuthenticated("The user or the password is wrong.")
    with transaction(engine) as session:
        session.execute(delete(Token).where(Token.expires_at < func.now()))
        token = new_token(session, user.id)
    return {"token": token, "expires_in": int(LIFE.total_seconds()), "role": user.role}


def logout(engine: Engine, token: str) -> None:
    with transaction(engine) as session:
        session.execute(delete(Token).where(Token.hash == hash_token(token)))


def person_of(engine: Engine, token: str | None) -> Person:
    """The person is read again at each request, so a disabled user or a new role counts at once."""
    if token:
        with transaction(engine) as session:
            found = session.execute(
                select(User.id, User.username, User.role).join(Token, Token.user_id == User.id)
                .where(Token.hash == hash_token(token), Token.expires_at > func.now(), User.active)).one_or_none()
        if found:
            return Person(*found)
    raise NotAuthenticated("Log in first, and send the token.")
