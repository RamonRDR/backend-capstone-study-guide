"""The rules of the stock, without HTTP and without a database, so that each one can be tested alone."""

PURCHASE, SALE, CORRECTION, TRANSFER = "purchase", "sale", "correction", "transfer"
SELLER, MANAGER = "seller", "manager"
USERNAME, LONGEST_NAME = r"^[a-z0-9]+([.-][a-z0-9]+)*$", 40  # who adds a person and who logs in follow the same rule
OPEN, RELEASED, DELIVERED = "open", "released", "delivered"


class Refusal(Exception):
    """The request was understood, and a rule says no. The extra values go to the client."""

    def __init__(self, detail: str, **extra: object) -> None:
        super().__init__(detail)
        self.detail, self.extra = detail, extra


class NotAuthenticated(Refusal):
    pass


class NotAllowed(Refusal):
    pass


class NotFound(Refusal):
    pass


class AlreadyExists(Refusal):
    pass


class NotEnoughUnits(Refusal):
    pass


class BalanceChanged(Refusal):
    pass


class ReservationClosed(Refusal):
    pass


class KeyReused(Refusal):
    pass


class InvalidRequest(Refusal):
    def __init__(self, field: str, message: str) -> None:
        super().__init__(message, errors=[{"field": field, "message": message}])


def check_units(quantity: int) -> None:
    if quantity < 1:
        raise InvalidRequest("quantity", "The quantity must be at least 1.")


def check_manager(role: str) -> None:
    if role != MANAGER:
        raise NotAllowed("Only a manager may do this.")


def check_reason(role: str, reason: str) -> None:
    """Sellers buy and sell. A correction changes the number without a customer or a supplier."""
    if reason == CORRECTION:
        check_manager(role)


def change_for(reason: str, quantity: int) -> int:
    """Turn what the client says into the change of the balance."""
    if reason == CORRECTION:
        if quantity == 0:
            raise InvalidRequest("quantity", "A correction must change something.")
        return quantity
    check_units(quantity)
    return quantity if reason == PURCHASE else -quantity


def balance_after(balance: int, reserved: int, change: int, sku: str, warehouse: str) -> int:
    """Whatever leaves must be available, also in a correction: units set aside are not available."""
    available = balance - reserved
    if change < 0 and -change > available:
        raise NotEnoughUnits(f"{available} units of {sku} are available in {warehouse}.", available=available)
    return balance + change


def change_of_count(balance: int, seen: int, counted: int) -> int:
    """When the number on the screen is old, only a new count can say what is really missing."""
    if counted < 0:
        raise InvalidRequest("counted", "A shelf cannot have less than 0 units.")
    if balance != seen:
        raise BalanceChanged(f"The balance is now {balance}. Count again.", balance=balance)
    return counted - balance


def check_transfer(origin: str, destination: str, quantity: int) -> None:
    check_units(quantity)
    if origin == destination:
        raise InvalidRequest("destination", "The destination must be another warehouse.")


def check_open(state: str) -> None:
    """A reservation leaves the state "open" once, and never comes back."""
    if state != OPEN:
        raise ReservationClosed(f"The reservation was already {state}.", state=state)
