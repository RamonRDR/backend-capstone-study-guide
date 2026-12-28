import pytest

from app.settings import DATABASE_URL, Settings, load_settings


@pytest.mark.parametrize("environment", [
    {},
    {DATABASE_URL: ""},
    {DATABASE_URL: "sqlite:///secret.db"},
    {DATABASE_URL: "postgresql://ana:secret@localhost/stock"},
])
def test_a_missing_or_wrong_address_stops_the_service_without_showing_it(environment):
    with pytest.raises(RuntimeError, match=DATABASE_URL) as error:
        load_settings(environment)
    assert "secret" not in str(error.value)


def test_the_password_is_not_in_the_representation():
    url = "postgresql+psycopg://ana:secret@localhost/stock"
    settings = load_settings({DATABASE_URL: url})
    assert settings == Settings(url)
    assert "secret" not in repr(settings)
