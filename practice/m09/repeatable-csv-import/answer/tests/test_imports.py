"""The import of a file, sent once, again and with mistakes."""
import pytest

HEADER = "reference,sku,warehouse,reason,quantity"
GOOD = ["P-1,SWITCH-1,NORTH,purchase,10", "P-2,SWITCH-1,NORTH,sale,4"]


def send(shop, *lines, headers=None, header=HEADER):
    content = "\n".join([header, *lines, ""]).encode()
    return shop.post("/imports", content=content, headers={"Content-Type": "text/csv"} | (headers or {}))


def switches(shop):
    return shop.get("/products/SWITCH-1/balances").json()["balances"][0]["quantity"]


def test_the_same_file_changes_the_stock_once(shop):
    assert send(shop, *GOOD).json() == {"accepted": 2, "repeated": 0, "refused": []}
    assert send(shop, *GOOD).json() == {"accepted": 0, "repeated": 2, "refused": []}
    assert switches(shop) == 6


def test_a_wrong_line_does_not_stop_the_others_and_can_be_corrected(shop):
    report = send(shop, "P-0,SWITCH-1,NORTH,sale,1", *GOOD).json()
    assert (report["accepted"], [(one["line"], one["type"]) for one in report["refused"]]) == (2, [(2, "/problems/not-enough-units")])
    assert send(shop, "P-0,SWITCH-1,NORTH,sale,1", *GOOD).json() == {"accepted": 1, "repeated": 2, "refused": []}


def test_a_reference_keeps_its_first_values(shop):
    send(shop, *GOOD)
    report = send(shop, "P-1,SWITCH-1,NORTH,purchase,99").json()
    assert report["refused"][0]["type"] == "/problems/key-reused" and switches(shop) == 6


@pytest.mark.parametrize("quantity", ["1_000", " 5", "5.0", "", "+5", "\u0665"])
def test_a_quantity_is_only_digits(shop, quantity):
    refused, = send(shop, f"P-1,SWITCH-1,NORTH,purchase,{quantity}").json()["refused"]
    assert refused["detail"].startswith("quantity") and switches(shop) == 0


def test_a_forgotten_quote_refuses_only_its_line(shop):
    report = send(shop, '"P-0,SWITCH-1,NORTH,purchase,1', *GOOD).json()
    assert report["accepted"] == 2 and [one["line"] for one in report["refused"]] == [2]


def test_a_file_that_is_not_ours_records_nothing(shop):
    assert send(shop, *GOOD, header=HEADER.replace(",", ";")).status_code == 422
    assert send(shop, *(f"P-{n},SWITCH-1,NORTH,purchase,1" for n in range(501))).status_code == 413
    assert switches(shop) == 0
