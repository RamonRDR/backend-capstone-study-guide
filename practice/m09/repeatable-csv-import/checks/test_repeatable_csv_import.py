"""The fixed tests of the project. They use the fixtures of Stockhouse."""
import json
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from alembic import command
from sqlalchemy import text

from tools.contract import PROMISED, breaking_changes, current

HEADER = "reference,sku,warehouse,reason,quantity"
WAITING = text("""
WITH RECURSIVE waiting AS (
    SELECT pg_backend_pid() AS pid
    UNION
    SELECT l.pid FROM pg_locks AS l JOIN waiting AS w ON NOT l.granted AND w.pid = ANY(pg_blocking_pids(l.pid))
)
SELECT count(*) - 1 FROM waiting
""")


def post(shop, content, headers=None):
    return shop.post("/imports", content=content, headers={"Content-Type": "text/csv"} | (headers or {}))


def send(shop, *lines, headers=None):
    response = post(shop, "\n".join([HEADER, *lines, ""]).encode(), headers)
    assert response.status_code == 200, response.text
    report = response.json()
    assert set(report) == {"accepted", "repeated", "refused"}
    assert all(set(one) == {"line", "reference", "type", "detail"} for one in report["refused"])
    return report["accepted"], report["repeated"], [
        (one["line"], one["reference"], one["type"].removeprefix("/problems/")) for one in report["refused"]]


def refusal(response):
    return response.status_code, response.json()["type"].removeprefix("/problems/")


def units(shop, sku="SWITCH-1"):
    return [line["quantity"] for line in shop.get(f"/products/{sku}/balances").json()["balances"]]


GOOD = ["P-1,SWITCH-1,NORTH,purchase,10", "P-2,SWITCH-1,NORTH,sale,4", "P-3,SWITCH-1,SOUTH,purchase,7"]


def test_every_line_becomes_a_movement_with_its_author(shop, as_seller):
    assert send(shop, *GOOD, headers=as_seller) == (3, 0, [])
    assert units(shop) == [6, 7]
    lines = shop.get("/products/SWITCH-1/movements").json()["items"]
    assert [(one["change"], one["reason"], one["by"]) for one in lines] == [
        (7, "purchase", "ana"), (-4, "sale", "ana"), (10, "purchase", "ana")]


def test_the_same_file_again_changes_nothing(shop, as_seller):
    send(shop, *GOOD)
    assert send(shop, *GOOD) == (0, 3, [])
    assert send(shop, *GOOD, headers=as_seller) == (0, 3, [])
    assert units(shop) == [6, 7]


def test_a_longer_file_records_only_the_new_lines(shop):
    send(shop, *GOOD)
    assert send(shop, *GOOD, "P-4,SWITCH-1,SOUTH,purchase,1") == (1, 3, [])
    assert units(shop) == [6, 8]


def test_a_refused_line_does_not_stop_the_others(shop):
    lines = ["A-1,SWITCH-1,NORTH,sale,1", *GOOD, "A-2,NOTHING,NORTH,purchase,1", "A-3,SWITCH-1,EAST,purchase,1",
             "A-4,SWITCH-1,NORTH,gift,1", "A-5,SWITCH-1,NORTH,sale,0", "A-6,switch 1,NORTH,sale,1"]
    assert send(shop, *lines) == (3, 0, [
        (2, "A-1", "not-enough-units"), (6, "A-2", "not-found"), (7, "A-3", "not-found"), (8, "A-4", "invalid-request"),
        (9, "A-5", "invalid-request"), (10, "A-6", "invalid-request")])
    assert units(shop) == [6, 7]


def test_a_refused_line_can_be_corrected_and_sent_again(shop):
    wrong = "A-1,SWITCH-1,NORTH,sale,1"
    assert send(shop, wrong) == (0, 0, [(2, "A-1", "not-enough-units")])
    assert send(shop, GOOD[0], wrong) == (2, 0, [])
    assert send(shop, "A-2,SWITCH-1,NORTH,sale,100") == (0, 0, [(2, "A-2", "not-enough-units")])
    assert send(shop, "A-2,SWITCH-1,NORTH,sale,1") == (1, 0, []) and units(shop) == [8, 0]


@pytest.mark.parametrize("changed", [
    "P-1,SWITCH-1,NORTH,purchase,11", "P-1,SWITCH-1,SOUTH,purchase,10", "P-1,LAMP-E27,NORTH,purchase,10"])
def test_a_known_reference_with_other_values_is_refused(shop, changed):
    send(shop, GOOD[0])
    assert send(shop, changed) == (0, 0, [(2, "P-1", "key-reused")])
    assert (units(shop), units(shop, "LAMP-E27")) == ([10, 0], [25, 0])


def test_a_repeated_line_in_the_same_file_counts_once(shop):
    assert send(shop, GOOD[0], GOOD[0]) == (1, 1, []) and units(shop) == [10, 0]


def test_a_seller_cannot_correct_with_a_file(shop, as_seller):
    correction = "C-1,LAMP-E27,NORTH,correction,-1"
    assert send(shop, correction, GOOD[0], headers=as_seller) == (1, 0, [(2, "C-1", "not-allowed")])
    assert send(shop, correction) == (1, 0, []) and units(shop, "LAMP-E27") == [24, 0]


@pytest.mark.parametrize("quantity", ["1_000", " 5", "5.0", "1e3", "ten", "", "\u0665", "1000001"])
def test_a_quantity_that_is_not_plain_digits_is_refused(shop, quantity):
    response = post(shop, f"{HEADER}\nP-1,SWITCH-1,NORTH,purchase,{quantity}\n".encode())
    refused, = response.json()["refused"]
    assert refused["type"] == "/problems/invalid-request" and "quantity" in refused["detail"]
    assert units(shop) == [0, 0]


@pytest.mark.parametrize("wrong", ['"A-1,SWITCH-1,NORTH,purchase,1', "A-1,SWITCH-1,NORTH", "A-1,SWITCH-1,NORTH,purchase,1,1",
                                   ",SWITCH-1,NORTH,purchase,1", "A" * 41 + ",SWITCH-1,NORTH,purchase,1"])
def test_a_broken_line_refuses_only_itself(shop, wrong):
    accepted, repeated, refused = send(shop, wrong, *GOOD)
    assert (accepted, repeated, [(line, kind) for line, _, kind in refused]) == (3, 0, [(2, "invalid-request")])


def test_a_file_of_a_spreadsheet_is_accepted(shop):
    """An invisible mark at the beginning, line breaks of Windows, an empty line, and no line break at the end."""
    content = "\ufeff" + "\r\n".join([HEADER, GOOD[0], "", "A-1,SWITCH-1,NORTH,sale,99"])
    report = post(shop, content.encode()).json()
    assert (report["accepted"], [one["line"] for one in report["refused"]]) == (1, [4])


@pytest.mark.parametrize("content", [
    b"", b"\n".join([HEADER.replace(",", ";").encode(), b"P-1;SWITCH-1;NORTH;purchase;10"]),
    b"sku,reference,warehouse,reason,quantity\nSWITCH-1,P-1,NORTH,purchase,10", GOOD[0].encode(),
    HEADER.encode() + b"\n" + GOOD[0].encode() + b"\nP-9,\xff,NORTH,purchase,1"])
def test_a_file_with_another_shape_records_nothing(shop, content):
    assert refusal(post(shop, content)) == (422, "invalid-request") and units(shop) == [0, 0]


def test_a_file_has_a_limit_of_lines(shop):
    lines = [f"P-{number},SWITCH-1,NORTH,purchase,1" for number in range(501)]
    assert refusal(post(shop, "\n".join([HEADER, *lines]).encode())) == (413, "too-large")
    assert units(shop) == [0, 0]
    assert send(shop, *(f"P-{number},NOTHING,NORTH,purchase,1" for number in range(500)))[0] == 0


def test_a_file_has_a_limit_of_size_and_the_other_bodies_keep_theirs(shop):
    start = f"{HEADER}\n{GOOD[0]}\n".encode()
    assert refusal(post(shop, start + b"\n" * (256 * 1024 + 1 - len(start)))) == (413, "too-large")
    assert post(shop, start + b"\n" * (256 * 1024 - len(start))).json()["accepted"] == 1
    assert refusal(shop.post("/movements", content=b"x" * (16 * 1024 + 1))) == (413, "too-large")


def test_nobody_imports_without_a_login(shop):
    response = post(shop, "\n".join([HEADER, *GOOD]).encode(), {"Authorization": "Bearer wrong"})
    assert refusal(response) == (401, "not-authenticated") and units(shop) == [0, 0]


def test_the_same_file_twice_at_once_is_recorded_once(shop, engine):
    """The test holds the balance, so both files are in the middle of their work at the same time."""
    file = f"{HEADER}\nP-1,LAMP-E27,NORTH,sale,10\n".encode()
    with ThreadPoolExecutor(2) as pool, engine.connect() as first:
        first.execute(text("SELECT quantity FROM balances WHERE quantity = 25 FOR UPDATE"))
        both = [pool.submit(post, shop, file) for _ in range(2)]
        limit = time.monotonic() + 5
        while first.scalar(WAITING) < 2 and time.monotonic() < limit:
            time.sleep(0.01)
        seen = first.scalar(WAITING)
        first.rollback()
        answers = [one.result(timeout=10) for one in both]
    assert seen == 2 and [one.status_code for one in answers] == [200, 200]
    assert sorted((one.json()["accepted"], one.json()["repeated"]) for one in answers) == [(0, 1), (1, 0)]
    assert units(shop, "LAMP-E27") == [15, 0]


def test_the_migration_agrees_with_the_models_and_goes_back(alembic):
    command.upgrade(alembic, "head")
    command.check(alembic)
    command.downgrade(alembic, "0004")


def test_what_was_promised_before_still_works():
    assert breaking_changes(json.loads(PROMISED.read_text(encoding="utf-8")), current()) == []
