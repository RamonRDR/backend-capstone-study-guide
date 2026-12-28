"""What enters and leaves the API. The rules of the stock are in rules.py; here is only the shape."""
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.rules import LONGEST_NAME, USERNAME

CODE = r"^[A-Z0-9]+(-[A-Z0-9]+)*$"
TEXT = r"^[^\x00-\x1f\x7f]+$"  # no line break and no other control character
MOST = 1_000_000  # more than any shelf of Lumen holds, and far from the limit of the column

Sku = Annotated[str, Field(max_length=40, pattern=CODE, examples=["LAMP-E27"])]
Code = Annotated[str, Field(max_length=20, pattern=CODE, examples=["NORTH"])]
Name = Annotated[str, Field(max_length=200, pattern=TEXT)]
# One @ with something on each side. Only a message that arrives proves that an address exists.
Email = Annotated[str, Field(max_length=254, pattern=r"^[^@\s\x00-\x1f\x7f]+@[^@\s\x00-\x1f\x7f]+$", examples=["orders@brightco.example"])]
Units = Annotated[int, Field(le=MOST, description="At least 1.")]
Reference = Annotated[str, Field(max_length=40, pattern=TEXT, description="The number of an order, never the name of a person.")]


class Body(BaseModel):
    """What a client sends. An unknown field is an error, and "10" is not the number 10."""
    model_config = ConfigDict(extra="forbid", strict=True)


class Login(Body):
    username: Annotated[str, Field(max_length=LONGEST_NAME, pattern=USERNAME, examples=["ana"])]
    password: Annotated[str, Field(min_length=1, max_length=200)]


class LoggedIn(BaseModel):
    token: str
    expires_in: Annotated[int, Field(description="In seconds.")]
    role: Literal["seller", "manager"]


class NewProduct(Body):
    sku: Sku
    name: Name


class Product(BaseModel):
    sku: str
    name: str


class NewWarehouse(Body):
    code: Code
    name: Name


class Warehouse(BaseModel):
    code: str
    name: str


class NewSupplier(Body):
    code: Code
    name: Name
    email: Email


class Supplier(BaseModel):
    code: str
    name: str
    email: str


class SupplierPage(BaseModel):
    items: list[Supplier]
    next: str | None


class NewMovement(Body):
    sku: Sku
    warehouse: Code
    reason: Literal["purchase", "sale", "correction"]
    quantity: Annotated[int, Field(ge=-MOST, le=MOST, description="At least 1. Only a correction may be negative, when units are missing.")]


class RecordedMovement(BaseModel):
    id: int
    sku: str
    warehouse: str
    change: int
    reason: str
    balance: int


class NewTransfer(Body):
    sku: Sku
    origin: Code
    destination: Code
    quantity: Units


class RecordedTransfer(BaseModel):
    sku: str
    origin: str
    destination: str
    quantity: int
    origin_balance: int
    destination_balance: int


class NewReservation(Body):
    sku: Sku
    warehouse: Code
    quantity: Units
    reference: Reference


class Reservation(BaseModel):
    id: int
    sku: str
    warehouse: str
    quantity: int
    reference: str
    state: Literal["open", "released", "delivered"]


class ProductLine(Product):
    quantity: int
    available: int


class ProductPage(BaseModel):
    items: list[ProductLine]
    next: str | None


class BalanceLine(BaseModel):
    warehouse: str
    quantity: int
    available: int


class Balances(BaseModel):
    sku: str
    balances: list[BalanceLine]


class MovementLine(BaseModel):
    id: int
    warehouse: str
    change: int
    reason: str
    created_at: datetime
    by: Annotated[str | None, Field(description="Only for a manager. It is null for a movement from before the login.")] = None


class MovementPage(BaseModel):
    items: list[MovementLine]
    next: int | None


class Problem(BaseModel):
    type: str
    title: str
    status: int
    detail: str
