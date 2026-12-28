"""Your tests of the suppliers. Most of them are missing on purpose: write them before the code that they need."""
BRIGHT = {"code": "BRIGHT-CO", "name": "Bright and Company", "email": "orders@brightco.example"}


def test_a_manager_adds_a_supplier(shop):
    response = shop.post("/suppliers", json=BRIGHT)
    assert (response.status_code, response.json()) == (201, BRIGHT)
