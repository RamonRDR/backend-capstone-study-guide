"""The fixed tests of the challenge. The lamp has 3 movements in North, and 2 newer ones in South."""
import pytest

PATH = "/products/LAMP-E27/movements"


def pages(shop, **parameters):
    """Read as a client does: until "next" is null."""
    found, after = [], {}
    for _ in range(10):
        page = shop.get(PATH, params=parameters | after).json()
        found.append([line["change"] for line in page["items"]])
        if page["next"] is None:
            return found
        after = {"after": page["next"]}
    raise AssertionError("the pages do not end")


def test_each_page_is_full_until_the_last_one(shop):
    assert pages(shop, warehouse="NORTH", limit=2) == [[-3, -12], [40]]


def test_the_list_ends_with_the_last_line_of_the_warehouse(shop):
    assert pages(shop, warehouse="NORTH", limit=3) == [[-3, -12, 40]]


def test_no_line_is_lost_or_of_another_warehouse(shop):
    read = [[change for page in pages(shop, warehouse=code, limit=1) for change in page] for code in ("NORTH", "SOUTH")]
    assert read == [[-3, -12, 40], [-20, 20]]


def test_a_warehouse_without_movements_has_an_empty_list(shop):
    shop.post("/warehouses", json={"code": "EAST", "name": "East"})
    answer = shop.get(PATH, params={"warehouse": "EAST"})
    assert (answer.status_code, answer.json()) == (200, {"items": [], "next": None})


def test_an_unknown_warehouse_is_not_an_empty_one(shop):
    answer = shop.get(PATH, params={"warehouse": "WEST"})
    assert (answer.status_code, answer.json().get("type")) == (404, "/problems/not-found")


@pytest.mark.parametrize("code", ["north", "", "N" * 21])
def test_a_code_with_a_wrong_format_is_refused(shop, code):
    answer = shop.get(PATH, params={"warehouse": code})
    assert (answer.status_code, answer.json().get("type")) == (422, "/problems/invalid-request")


def test_without_the_parameter_nothing_changes(shop):
    assert pages(shop, limit=3) == [[-20, 20, -3], [-12, 40]]
