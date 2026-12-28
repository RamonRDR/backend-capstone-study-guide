"""The fixed tests of the challenge. They use the fixtures of Stockhouse."""


def names(session):
    from app.models import Warehouse
    return {row.code: row.name for row in session.query(Warehouse)}


def test_the_same_code_is_refused(shop):
    answer = shop.post("/warehouses", json={"code": "NORTH", "name": "Another name"})
    assert (answer.status_code, answer.json()["type"]) == (409, "/problems/already-exists")


def test_the_refusal_changes_nothing(shop, session):
    before = names(session)
    shop.post("/warehouses", json={"code": "NORTH", "name": "Another name"})
    session.expire_all()
    assert names(session) == before


def test_two_warehouses_may_have_the_same_name(shop):
    codes = [shop.post("/warehouses", json={"code": code, "name": "Annex"}).status_code for code in ("EAST", "WEST")]
    assert codes == [201, 201]
