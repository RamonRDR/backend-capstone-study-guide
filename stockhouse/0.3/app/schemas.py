"""What enters and leaves the API. The rules of the stock are in rules.py; here is only the shape."""
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field

Sku = Annotated[str, Field(max_length=40, pattern=r"^[A-Z0-9]+(-[A-Z0-9]+)*$", examples=["LAMP-E27"])]
Code = Annotated[str, Field(max_length=20, pattern=r"^[A-Z0-9]+(-[A-Z0-9]+)*$", examples=["NORTH"])]
Name = Annotated[str, Field(min_length=1, max_length=200)]
Units = Annotated[int, Field(description="At least 1.")]


class Product(BaseModel):
    sku: Sku
    name: Name


class Warehouse(BaseModel):
    code: Code
    name: Name


class NewMovement(BaseModel):
    sku: str
    warehouse: str
    reason: Literal["purchase", "sale", "correction"]
    quantity: Annotated[int, Field(description="At least 1. Only a correction may be negative, when units are missing.")]


class RecordedMovement(BaseModel):
    id: int
    sku: str
    warehouse: str
    change: int
    reason: str
    balance: int


class NewTransfer(BaseModel):
    sku: str
    origin: str
    destination: str
    quantity: Units


class RecordedTransfer(NewTransfer):
    origin_balance: int
    destination_balance: int


class NewReservation(BaseModel):
    sku: str
    warehouse: str
    quantity: Units
    reference: Annotated[str, Field(min_length=1, max_length=40, description="The number of an order, never the name of a person.")]


class Reservation(NewReservation):
    id: int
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


class MovementPage(BaseModel):
    items: list[MovementLine]
    next: int | None


class Problem(BaseModel):
    type: str
    title: str
    status: int
    detail: str
