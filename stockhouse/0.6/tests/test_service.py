from app import __version__


def test_health_reports_the_version(client):
    response = client.get("/health")
    assert (response.status_code, response.json()) == (200, {"status": "ok", "version": __version__})


def test_ready_when_the_tables_exist(client):
    response = client.get("/ready")
    assert (response.status_code, response.json()) == (200, {"status": "ready"})


def test_alive_but_not_ready_without_the_database(client_without_database):
    assert client_without_database.get("/health").status_code == 200
    response = client_without_database.get("/ready")
    assert (response.status_code, response.json()) == (503, {"status": "database unavailable"})


def test_alive_but_not_ready_without_the_tables(client_without_tables):
    assert client_without_tables.get("/health").status_code == 200
    response = client_without_tables.get("/ready")
    assert (response.status_code, response.json()) == (503, {"status": "database not migrated"})


def test_the_contract_names_the_state_of_the_service(client):
    contract = client.get("/openapi.json").json()
    assert contract["info"]["version"] == __version__
    assert sorted(contract["paths"]["/health"]["get"]["responses"]) == ["200"]
    assert sorted(contract["paths"]["/ready"]["get"]["responses"]) == ["200", "503"]
