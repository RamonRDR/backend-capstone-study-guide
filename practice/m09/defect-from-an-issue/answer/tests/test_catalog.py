import pytest


def test_a_new_product_and_a_new_warehouse(shop):
    assert shop.post("/products", json={"sku": "PLUG-3", "name": "Plug, 3 pins"}).status_code == 201
    assert shop.post("/warehouses", json={"code": "EAST", "name": "East"}).status_code == 201
    assert shop.get("/products/PLUG-3/balances").json() == {"sku": "PLUG-3", "balances": [
        {"warehouse": code, "quantity": 0, "available": 0} for code in ("EAST", "NORTH", "SOUTH")]}


@pytest.mark.parametrize(("path", "body"), [
    ("/products", {"sku": "LAMP-E27", "name": "Again"}), ("/warehouses", {"code": "NORTH", "name": "Again"})])
def test_a_code_never_repeats(shop, path, body):
    response = shop.post(path, json=body)
    assert (response.status_code, response.json()["type"]) == (409, "/problems/already-exists")


@pytest.mark.parametrize("body", [{"sku": "lamp e27", "name": "Lamp"}, {"sku": "LAMP-1", "name": ""}, {"sku": "LAMP-1"}])
def test_a_wrong_product(shop, body):
    response = shop.post("/products", json=body)
    assert (response.status_code, response.json()["type"]) == (422, "/problems/invalid-request")


def test_the_list_that_helps_to_decide_what_to_buy(shop):
    shop.post("/reservations", json={"sku": "CABLE-10", "warehouse": "NORTH", "quantity": 60, "reference": "ORDER-7"})
    items = shop.get("/products").json()["items"]
    assert [(one["sku"], one["quantity"], one["available"]) for one in items] == [
        ("CABLE-10", 65, 5), ("LAMP-E27", 25, 25), ("SWITCH-1", 0, 0)]


def test_units_set_aside_in_one_warehouse_do_not_reduce_the_other(shop):
    """South showed 3 of its 8 switches, because 5 were set aside in North. Both warehouses need units here."""
    for warehouse, quantity in (("NORTH", 9), ("SOUTH", 8)):
        shop.post("/movements", json={"sku": "SWITCH-1", "warehouse": warehouse, "reason": "purchase", "quantity": quantity})
    for warehouse, quantity in (("NORTH", 5), ("SOUTH", 1)):
        shop.post("/reservations", json={"sku": "SWITCH-1", "warehouse": warehouse, "quantity": quantity, "reference": "ORDER-7"})
    assert shop.get("/products/SWITCH-1/balances").json()["balances"] == [
        {"warehouse": "NORTH", "quantity": 9, "available": 4}, {"warehouse": "SOUTH", "quantity": 8, "available": 7}]


def test_closed_reservations_do_not_reduce_what_is_available(shop):
    for action in ("release", "deliver"):
        number = shop.post("/reservations", json={
            "sku": "CABLE-10", "warehouse": "NORTH", "quantity": 5, "reference": "ORDER-7"}).json()["id"]
        shop.post(f"/reservations/{number}/{action}")
    first = shop.get("/products").json()["items"][0]
    assert (first["quantity"], first["available"]) == (60, 60)


def read_pages(shop, path, limit, between=lambda: None):
    seen, after = [], None
    for _ in range(20):  # with a defect, the pages may never end
        page = shop.get(path, params={"limit": limit} | ({"after": after} if after else {})).json()
        seen += page["items"]
        after = page["next"]
        if after is None:
            return seen
        between()
    raise AssertionError("the pages do not end")


@pytest.mark.parametrize("limit", [1, 2, 3, 5, 6])
def test_pages_give_each_item_once(shop, limit):
    assert [one["sku"] for one in read_pages(shop, "/products", limit)] == ["CABLE-10", "LAMP-E27", "SWITCH-1"]
    changes = [one["change"] for one in read_pages(shop, "/products/LAMP-E27/movements", limit)]
    assert changes == [-20, 20, -3, -12, 40]


def test_a_sale_between_two_pages_repeats_nothing(shop):
    def sell():
        shop.post("/movements", json={"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": 1})

    numbers = [one["id"] for one in read_pages(shop, "/products/LAMP-E27/movements", 2, sell)]
    assert numbers == sorted(set(numbers), reverse=True) and len(numbers) == 5


@pytest.mark.parametrize("limit", [0, 101, "all"])
def test_a_page_has_a_limit(shop, limit):
    response = shop.get("/products", params={"limit": limit})
    assert (response.status_code, response.json()["errors"][0]["field"]) == (422, "limit")


def test_an_unknown_product_is_not_an_empty_one(shop):
    assert shop.get("/products/LAMP-E99/balances").status_code == 404
    assert shop.get("/products/LAMP-E99/movements").status_code == 404
    assert shop.get("/products/SWITCH-1/movements").json() == {"items": [], "next": None}


def test_an_address_that_does_not_exist_has_the_same_format(shop):
    response = shop.get("/depots")
    assert (response.status_code, response.headers["content-type"]) == (404, "application/problem+json")
    assert shop.put("/products").status_code == 405 and "allow" in shop.put("/products").headers
