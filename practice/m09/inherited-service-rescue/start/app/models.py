# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
"""The tables of Stockhouse. The migrations create them; this file only describes them to the code."""
from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Identity, Index, MetaData, String, func, text, true
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    # Every constraint gets a name that a later migration and an error message can use.
    metadata = MetaData(naming_convention={
        "pk": "%(table_name)s_pk",
        "uq": "%(table_name)s_%(column_0_name)s_unique",
        "fk": "%(table_name)s_%(column_0_name)s_fk",
        "ck": "%(table_name)s_%(constraint_name)s",
    })


class User(Base):
    """A person who may use the service. The row is disabled, never deleted: the history points to it."""
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('seller', 'manager')", name="known_role"),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    username: Mapped[str] = mapped_column(String(40), unique=True)
    password: Mapped[str] = mapped_column(String(200))  # the salt and the hash, never the password
    role: Mapped[str] = mapped_column(String(20))
    active: Mapped[bool] = mapped_column(Boolean, server_default=true())


class Token(Base):
    """Someone who logged in, until the moment in expires_at."""
    __tablename__ = "tokens"

    hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (CheckConstraint("sku ~ '^[A-Z0-9]+(-[A-Z0-9]+)*$'", name="sku_format"),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    sku: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(200))


class Warehouse(Base):
    __tablename__ = "warehouses"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(200))


class Balance(Base):
    """How many units of one product are in one warehouse now."""
    __tablename__ = "balances"
    __table_args__ = (CheckConstraint("quantity >= 0", name="never_negative"),)

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), primary_key=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), primary_key=True)
    quantity: Mapped[int]


class Movement(Base):
    """One change of a balance. A row is never edited or deleted: a mistake gets a correction."""
    __tablename__ = "movements"
    __table_args__ = (
        CheckConstraint("change <> 0", name="change_something"),
        CheckConstraint("reason IN ('purchase', 'sale', 'correction', 'transfer', 'return')", name="known_reason"),
        Index("movements_by_product", "product_id", "id"),
    )

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"))
    change: Mapped[int]
    reason: Mapped[str] = mapped_column(String(20))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))  # empty only before 0.4
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Reservation(Base):
    """Units set aside. While it is open, they stay in the balance and are not available."""
    __tablename__ = "reservations"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="something_aside"),
        CheckConstraint("state IN ('open', 'released', 'delivered')", name="known_state"),
        # Only the open ones are added up, and they are few.
        Index("reservations_open", "product_id", "warehouse_id", postgresql_where=text("state = 'open'")),
    )

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"))
    quantity: Mapped[int]
    reference: Mapped[str] = mapped_column(String(40))
    state: Mapped[str] = mapped_column(String(20), server_default="open")
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    closed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Return(Base):
    """Units of a sale that a customer brought back."""
    __tablename__ = "returns"
    __table_args__ = (CheckConstraint("quantity > 0", name="something_back"),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    movement_id: Mapped[int] = mapped_column(ForeignKey("movements.id"))
    quantity: Mapped[int]
    note: Mapped[str | None] = mapped_column(String(200))
    reason: Mapped[str] = mapped_column(String(20))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class RequestKey(Base):
    """A request that was already done, with its answer, so that a repetition changes nothing."""
    __tablename__ = "request_keys"

    key: Mapped[str] = mapped_column(String(80), primary_key=True)
    request: Mapped[dict[str, Any]] = mapped_column(JSONB)
    answer: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
