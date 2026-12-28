import pytest

from app import seed
from app.settings import DATABASE_URL, DATABASE_URL_FILE, ENVIRONMENT, Settings, load_settings

URL = "postgresql+psycopg://ana:secret@localhost/stock"
PUBLIC = "postgresql+psycopg://stockhouse:practice-only@localhost/stock"


@pytest.mark.parametrize("environment", [
    {},
    {DATABASE_URL: ""},
    {DATABASE_URL: "sqlite:///secret.db"},
    {DATABASE_URL: "postgresql://ana:secret@localhost/stock"},
    {DATABASE_URL: URL, DATABASE_URL_FILE: "secret"},
    {DATABASE_URL_FILE: "no/such/secret"},
])
def test_a_missing_or_wrong_address_stops_the_service_without_showing_it(environment):
    with pytest.raises(RuntimeError, match=DATABASE_URL) as error:
        load_settings(environment)
    assert "secret" not in str(error.value)


def test_the_password_is_not_in_the_representation():
    settings = load_settings({DATABASE_URL: URL})
    assert settings == Settings(URL)
    assert "secret" not in repr(settings)


def test_the_address_may_come_from_a_file(tmp_path):
    (tmp_path / "address").write_text(URL + "\n", encoding="utf-8")
    assert load_settings({DATABASE_URL_FILE: str(tmp_path / "address")}) == Settings(URL)


def test_the_public_password_needs_the_word_practice():
    assert load_settings({DATABASE_URL: PUBLIC, ENVIRONMENT: "practice"}) == Settings(PUBLIC, practice=True)
    for forgotten in ({}, {ENVIRONMENT: "shop"}, {ENVIRONMENT: "Practice"}):
        with pytest.raises(RuntimeError, match=ENVIRONMENT):
            load_settings({DATABASE_URL: PUBLIC} | forgotten)


def test_the_sample_people_never_enter_the_shop(monkeypatch):
    monkeypatch.setattr(seed, "load_settings", lambda: Settings(URL))
    with pytest.raises(SystemExit, match="public password"):
        seed.main()
