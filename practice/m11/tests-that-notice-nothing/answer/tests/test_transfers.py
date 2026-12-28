"""Units that go from one warehouse to another. North starts with 25 lamps, and South with none."""


def move(shop, quantity, origin="NORTH", destination="SOUTH"):
    return shop.post("/transfers", json={"sku": "LAMP-E27", "origin": origin, "destination": destination, "quantity": quantity})


def lamps(shop):
    return [line["quantity"] for line in shop.get("/products/LAMP-E27/balances").json()["balances"]]


def test_both_warehouses_change(shop):
    move(shop, 10)
    assert lamps(shop) == [15, 10]


def test_the_answer_has_the_two_balances(shop):
    answer = move(shop, 10).json()
    assert (answer["origin_balance"], answer["destination_balance"]) == (15, 10)


def test_the_history_says_that_it_was_a_transfer(shop):
    move(shop, 10)
    newest = shop.get("/products/LAMP-E27/movements", params={"limit": 2}).json()["items"]
    assert sorted((line["warehouse"], line["change"], line["reason"]) for line in newest) == [
        ("NORTH", -10, "transfer"), ("SOUTH", 10, "transfer")]


def test_the_same_warehouse_is_refused(shop):
    answer = move(shop, 10, "NORTH", "NORTH")
    assert (answer.status_code, answer.json()["type"]) == (422, "/problems/invalid-request")
    assert lamps(shop) == [25, 0]
