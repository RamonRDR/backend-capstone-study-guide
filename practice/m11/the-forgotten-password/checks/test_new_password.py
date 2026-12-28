"""The fixed tests of the challenge. They use the fixtures of Stockhouse."""
import io

import pytest

from app import users

NEW = "a long enough one"


def log_in(shop, password, username="ana"):
    return shop.post("/login", json={"username": username, "password": password}).status_code


def test_the_new_password_opens_and_the_old_one_does_not(shop, engine):
    users.change_password(engine, "ana", NEW)
    assert (log_in(shop, NEW), log_in(shop, "practice-only")) == (200, 401)


def test_whoever_was_inside_with_the_old_password_goes_out(shop, as_seller, engine):
    assert shop.get("/products", headers=as_seller).status_code == 200
    users.change_password(engine, "ana", NEW)
    assert shop.get("/products", headers=as_seller).status_code == 401


def test_the_other_people_stay_inside(shop, engine):
    users.change_password(engine, "ana", NEW)
    assert shop.get("/products").status_code == 200
    assert log_in(shop, "practice-only", "marina") == 200


def test_a_short_password_is_refused_and_the_old_one_stays(shop, engine):
    with pytest.raises(SystemExit):
        users.change_password(engine, "ana", "eleven char")
    assert log_in(shop, "practice-only") == 200


def test_an_unknown_name_is_refused(session, engine):
    with pytest.raises(SystemExit):
        users.change_password(engine, "carla", NEW)


def test_a_disabled_person_stays_disabled(shop, engine):
    users.disable(engine, "ana")
    users.change_password(engine, "ana", NEW)
    assert log_in(shop, NEW) == 401


def test_the_command_reads_the_password_from_the_input(shop, monkeypatch, capsys, url):
    monkeypatch.setattr("sys.stdin", io.StringIO(NEW + "\n"))
    monkeypatch.setattr("sys.argv", ["users", "password", "ana"])
    users.main()
    assert capsys.readouterr().out == "Done.\n" and log_in(shop, NEW) == 200
