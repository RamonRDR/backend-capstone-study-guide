# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
"""Who may do what. The table is in docs/roles.md."""
import io
import logging
import re

import pytest
from sqlalchemy import func, select, text, update
from sqlalchemy.exc import DataError

from app import access, users
from app.database import transaction
from app.models import Reservation, Token, User

OPEN_ON_PURPOSE = {("GET", "/health"), ("GET", "/ready"), ("POST", "/login")}
LAMP = {"sku": "LAMP-E27", "warehouse": "NORTH"}
SALE = LAMP | {"reason": "sale", "quantity": 1}


def refusal(response):
    return response.status_code, response.json()["type"].removeprefix("/problems/")


def log_in(client, username="ana", password="practice-only"):
    return client.post("/login", json={"username": username, "password": password})


def test_no_operation_is_open_by_accident(client):
    """It reads the list from the contract, so a route that someone adds tomorrow is also tried."""
    closed = 0
    for path, methods in client.get("/openapi.json").json()["paths"].items():
        for method, operation in methods.items():
            if (method.upper(), path) in OPEN_ON_PURPOSE:
                assert "security" not in operation
                continue
            for headers in ({}, {"Authorization": "Bearer wrong"}, {"Authorization": "Basic YW5hOmFuYQ=="}):
                response = client.request(method, re.sub(r"{\w+}", "1", path), headers=headers)
                assert refusal(response) == (401, "not-authenticated"), (method, path)
                assert response.headers["www-authenticate"] == "Bearer"
            assert {"401", "503"} <= set(operation["responses"])
            closed += 1
    assert closed == 16


def test_a_person_logs_in_works_and_logs_out(shop):
    answer = log_in(shop).json()
    assert (answer["role"], answer["expires_in"]) == ("seller", 3600)
    headers = {"Authorization": "Bearer " + answer["token"]}
    assert shop.post("/movements", json=SALE, headers=headers).status_code == 201
    assert shop.post("/logout", headers=headers).status_code == 204
    assert refusal(shop.post("/movements", json=SALE, headers=headers)) == (401, "not-authenticated")


def test_a_wrong_user_and_a_wrong_password_look_the_same(shop):
    wrong = [log_in(shop, password="practice"), log_in(shop, username="nobody")]
    assert [one.status_code for one in wrong] == [401, 401]
    assert wrong[0].json() == wrong[1].json()


def test_an_old_token_and_a_disabled_person_stop_working(session, shop, as_seller, engine):
    session.execute(update(Token).values(expires_at=func.now()).where(
        Token.user_id == select(User.id).filter_by(username="ana").scalar_subquery()))
    session.commit()
    assert shop.get("/products", headers=as_seller).status_code == 401
    assert shop.get("/products").status_code == 200
    users.disable(engine, "marina")
    assert shop.get("/products").status_code == 401
    assert log_in(shop, "marina").status_code == 401


@pytest.mark.parametrize(("path", "body"), [
    ("/products", {"sku": "PLUG-3", "name": "Plug"}), ("/warehouses", {"code": "EAST", "name": "East"}),
    ("/movements", LAMP | {"reason": "correction", "quantity": 1})])
def test_only_a_manager(shop, as_seller, path, body):
    assert refusal(shop.post(path, json=body, headers=as_seller)) == (403, "not-allowed")
    assert shop.post(path, json=body).status_code == 201


def test_a_seller_does_everything_else(shop, as_seller):
    def post(path, body=None):
        return shop.post(path, json=body, headers=as_seller)

    assert post("/movements", SALE).status_code == post("/movements", SALE | {"reason": "purchase"}).status_code == 201
    assert post("/transfers", {"sku": "LAMP-E27", "origin": "NORTH", "destination": "SOUTH", "quantity": 1}).status_code == 201
    numbers = [post("/reservations", LAMP | {"quantity": 1, "reference": "ORDER-7"}).json()["id"] for _ in range(2)]
    assert post(f"/reservations/{numbers[0]}/release").status_code == post(f"/reservations/{numbers[1]}/deliver").status_code == 200
    for path in ("/products", "/products/LAMP-E27/balances", "/products/LAMP-E27/movements", f"/reservations/{numbers[0]}"):
        assert shop.get(path, headers=as_seller).status_code == 200


def test_the_history_says_who_did_it_and_only_to_a_manager(shop, as_seller):
    shop.post("/movements", json=SALE, headers=as_seller)
    shop.post("/movements", json=LAMP | {"reason": "correction", "quantity": -1})
    seen = shop.get("/products/LAMP-E27/movements").json()["items"]
    assert [one["by"] for one in seen[:3]] == ["marina", "ana", None]
    assert all("by" not in one for one in shop.get("/products/LAMP-E27/movements", headers=as_seller).json()["items"])


def test_a_reservation_remembers_who_opened_and_who_closed_it(session, shop, as_seller):
    number = shop.post("/reservations", json=LAMP | {"quantity": 1, "reference": "ORDER-7"}, headers=as_seller).json()["id"]
    shop.post(f"/reservations/{number}/deliver")
    names = dict(session.execute(select(User.id, User.username)).all())
    created, closed = session.execute(select(Reservation.created_by, Reservation.closed_by)).one()
    assert (names[created], names[closed]) == ("ana", "marina")
    assert shop.get("/products/LAMP-E27/movements").json()["items"][0]["by"] == "marina"


def test_the_key_of_one_person_does_not_show_the_answer_to_another(shop, as_seller):
    key = {"Idempotency-Key": "till-1-0042"}
    assert shop.post("/movements", json=SALE, headers=key).status_code == 201
    assert refusal(shop.post("/movements", json=SALE, headers=key | as_seller)) == (422, "key-reused")


def test_no_secret_is_kept_or_logged(session, shop, caplog):
    caplog.set_level(logging.DEBUG)
    token = log_in(shop).json()["token"]
    log_in(shop, password="a-wrong-secret")
    kept = str(session.execute(select(User.password)).all()) + str(session.execute(select(Token.hash)).all())
    for secret in (token, "practice-only", "a-wrong-secret"):
        assert secret not in kept and secret not in caplog.text


def test_a_wrong_body_does_not_come_back(shop):
    response = shop.post("/login", json={"username": "ana", "password": "practice-only", "pin": "4711"})
    assert response.status_code == 422 and response.json()["errors"][0]["field"] == "pin"
    assert "4711" not in response.text and "practice-only" not in response.text


def test_the_cost_of_a_guess_is_the_one_of_the_decision():
    assert (access.N, access.R, access.P) == (16384, 8, 5)


def test_two_equal_passwords_are_saved_differently():
    first, second = access.hash_password("the same words"), access.hash_password("the same words")
    assert first != second and access.hash_password("the same words", first.partition("$")[0]) == first


def test_the_command_adds_and_disables(session, shop, engine, monkeypatch, capsys, url):
    monkeypatch.setattr("sys.stdin", io.StringIO("a long enough one\n"))
    monkeypatch.setattr("sys.argv", ["users", "add", "bruno", "seller"])
    users.main()
    assert capsys.readouterr().out == "Done.\n"
    assert log_in(shop, "bruno", "a long enough one").status_code == 200
    for wrong in (("bruno", "a long enough one"), ("carla", "short")):
        with pytest.raises(SystemExit):
            users.add(engine, wrong[0], "seller", wrong[1])
    with pytest.raises(SystemExit):
        users.disable(engine, "carla")
    with pytest.raises(DataError) as error, transaction(engine) as session:  # the name is too long for the column
        session.add(User(username="a" * 41, role="seller", password=access.hash_password("a long enough one")))
    assert "$" not in str(error.value)  # it separates the salt from the hash


@pytest.mark.parametrize("name", ["Bruno", "bruno silva", "bruno.", "a" * 41, ""])
def test_a_name_that_could_never_log_in_is_refused(session, shop, engine, name):
    """The command and the login must agree. Bruno was added, and could not enter."""
    assert log_in(shop, name, "a long enough one").status_code == 422
    with pytest.raises(SystemExit, match="small letters"):
        users.add(engine, name, "seller", "a long enough one")


def test_without_the_database_nobody_enters(client_without_database):
    assert refusal(log_in(client_without_database)) == (503, "unavailable")
