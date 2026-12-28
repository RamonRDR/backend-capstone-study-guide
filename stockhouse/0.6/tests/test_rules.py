import pytest

from app import rules


@pytest.mark.parametrize(("reason", "quantity", "change"), [
    ("purchase", 10, 10), ("sale", 10, -10), ("correction", 3, 3), ("correction", -3, -3)])
def test_the_reason_gives_the_direction(reason, quantity, change):
    assert rules.change_for(reason, quantity) == change


@pytest.mark.parametrize(("reason", "quantity"), [("sale", 0), ("sale", -5), ("purchase", 0), ("correction", 0)])
def test_a_quantity_that_never_makes_sense(reason, quantity):
    with pytest.raises(rules.InvalidRequest) as refusal:
        rules.change_for(reason, quantity)
    assert refusal.value.extra["errors"][0]["field"] == "quantity"


@pytest.mark.parametrize(("balance", "reserved", "change", "after"), [
    (25, 0, -10, 15), (25, 0, -25, 0), (25, 20, -5, 20), (0, 0, 40, 40), (25, 25, 1, 26)])
def test_what_is_available_may_leave(balance, reserved, change, after):
    assert rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH") == after


@pytest.mark.parametrize(("balance", "reserved", "change", "available"), [(25, 0, -26, 25), (25, 20, -10, 5), (0, 0, -1, 0)])
def test_the_refusal_says_how_many_are_available(balance, reserved, change, available):
    with pytest.raises(rules.NotEnoughUnits) as refusal:
        rules.balance_after(balance, reserved, change, "LAMP-E27", "NORTH")
    assert refusal.value.extra == {"available": available}


def test_only_a_manager_corrects():
    rules.check_reason(rules.MANAGER, "correction")
    rules.check_reason(rules.SELLER, "sale")
    with pytest.raises(rules.NotAllowed):
        rules.check_reason(rules.SELLER, "correction")


@pytest.mark.parametrize("state", [rules.RELEASED, rules.DELIVERED])
def test_a_closed_reservation_stays_closed(state):
    rules.check_open(rules.OPEN)
    with pytest.raises(rules.ReservationClosed) as refusal:
        rules.check_open(state)
    assert refusal.value.extra == {"state": state}
