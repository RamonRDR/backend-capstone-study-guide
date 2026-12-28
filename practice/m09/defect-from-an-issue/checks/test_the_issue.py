"""The fixed tests of the project. They use the fixtures of Stockhouse."""
import pytest

SKU = "SWITCH-1"


def buy(shop, warehouse, quantity, sku=SKU):
    body = {"sku": sku, "warehouse": warehouse, "reason": "purchase", "quantity": quantity}
    assert shop.post("/movements", json=body).status_code == 201


def sell(shop, warehouse, quantity):
    return shop.post("/movements", json={"sku": SKU, "warehouse": warehouse, "reason": "sale", "quantity": quantity})


def set_aside(shop, warehouse, quantity, sku=SKU):
    body = {"sku": sku, "warehouse": warehouse, "quantity": quantity, "reference": "ORDER-7"}
    return shop.post("/reservations", json=body).json()["id"]


def available(shop, sku=SKU):
    return {line["warehouse"]: line["available"] for line in shop.get(f"/products/{sku}/balances").json()["balances"]}


@pytest.fixture
def switches(shop):
    """9 in North and 8 in South."""
    buy(shop, "NORTH", 9)
    buy(shop, "SOUTH", 8)
    return shop


def test_what_bruno_saw_in_south(switches):
    set_aside(switches, "NORTH", 5)
    assert available(switches) == {"NORTH": 4, "SOUTH": 8}


def test_a_warehouse_without_units_never_shows_less_than_zero(shop):
    set_aside(shop, "NORTH", 20, "CABLE-10")
    assert available(shop, "CABLE-10") == {"NORTH": 45, "SOUTH": 0}


def test_each_warehouse_takes_away_only_its_own_reservations(switches):
    set_aside(switches, "NORTH", 5)
    set_aside(switches, "SOUTH", 1)
    set_aside(switches, "SOUTH", 2)
    assert available(switches) == {"NORTH": 4, "SOUTH": 5}


def test_a_closed_reservation_and_another_product_do_not_count(switches):
    switches.post(f"/reservations/{set_aside(switches, 'SOUTH', 3)}/release")
    set_aside(switches, "NORTH", 10, "CABLE-10")
    assert available(switches) == {"NORTH": 9, "SOUTH": 8}


@pytest.mark.parametrize("warehouse", ["NORTH", "SOUTH"])
def test_the_screen_and_the_sale_agree_to_the_last_unit(switches, warehouse):
    set_aside(switches, "NORTH", 5)
    set_aside(switches, "SOUTH", 2)
    shown = available(switches)[warehouse]
    refused = sell(switches, warehouse, shown + 1)
    assert (refused.status_code, refused.json()["available"]) == (409, shown)
    assert sell(switches, warehouse, shown).status_code == 201 and available(switches)[warehouse] == 0


def test_the_list_of_products_agrees_with_its_warehouses(switches):
    set_aside(switches, "NORTH", 5)
    line = next(one for one in switches.get("/products").json()["items"] if one["sku"] == SKU)
    assert (line["quantity"], line["available"]) == (17, 12) and sum(available(switches).values()) == 12
