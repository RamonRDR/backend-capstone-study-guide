"""The list of people is for a manager, and has nothing that a person must not see."""


def test_only_a_manager_sees_the_people_and_nobody_sees_a_hash(shop, as_seller):
    assert shop.get("/people", headers=as_seller).status_code == 403
    assert shop.get("/people").json() == {"items": [
        {"username": "ana", "role": "seller", "active": True}, {"username": "marina", "role": "manager", "active": True}]}
