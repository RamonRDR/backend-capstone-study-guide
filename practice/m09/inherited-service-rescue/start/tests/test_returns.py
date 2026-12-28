# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
"""Returns, search and people. All of it passes."""


def sell(shop, quantity):
    return shop.post("/movements", json={"sku": "LAMP-E27", "warehouse": "NORTH", "reason": "sale", "quantity": quantity}).json()["id"]


def test_a_return(shop):
    response = shop.post("/returns", json={"sale": sell(shop, 10), "quantity": 2, "reason": "unwanted"})
    assert response.status_code == 201 and response.json()["recorded"]


def test_the_list_of_returns(shop):
    shop.post("/returns", json={"sale": sell(shop, 10), "quantity": 2, "reason": "unwanted"})
    assert len(shop.get("/returns").json()["items"]) == 1


def test_search(shop):
    assert shop.get("/products/search", params={"name": "lamp"}).json()["items"][0]["sku"] == "LAMP-E27"


def test_people(shop):
    assert len(shop.get("/people").json()["items"]) == 2
