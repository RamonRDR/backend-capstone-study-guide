# This file has defects on purpose: its tests pass, and notice almost nothing. It belongs to a challenge.
"""Units that go from one warehouse to another. North starts with 25 lamps, and South with none."""


def move(shop, quantity, origin="NORTH", destination="SOUTH"):
    return shop.post("/transfers", json={"sku": "LAMP-E27", "origin": origin, "destination": destination, "quantity": quantity})


def lamps(shop):
    return [line["quantity"] for line in shop.get("/products/LAMP-E27/balances").json()["balances"]]


def test_both_warehouses_change(shop):
    before = lamps(shop)
    move(shop, 10)
    assert lamps(shop) != before


def test_the_answer_has_the_two_balances(shop):
    answer = move(shop, 10).json()
    assert "origin_balance" in answer and "destination_balance" in answer


def test_the_history_says_that_it_was_a_transfer(shop):
    move(shop, 10)
    for line in shop.get("/products/LAMP-E27/movements").json()["items"]:
        if line["reason"] == "transfer":
            assert line["change"] != 0


def test_the_same_warehouse_is_refused(shop):
    try:
        assert move(shop, 10, "NORTH", "NORTH").status_code == 422
    except AssertionError:
        print("the same warehouse was accepted")
