"""The fixed tests of the challenge. The lines have the format of app/logs.py, and the times are invented."""
import io
import json
import logging

from app import logs
from tools.causes import causes

AWAY = "connection refused"
DEFECT = "KeyError at routes.py:98 > catalog.py:45"


def line(second, event, number=None, **fields):
    entry = {"time": f"2026-12-28T10:00:{second:02}.000+00:00", "event": event, "request": number, **fields}
    return json.dumps({name: value for name, value in entry.items() if value is not None}) + "\n"


def away(second, number):
    return line(second, "database unavailable", number, reason=AWAY)


def defect(second, number):
    return line(second, "defect", number, error="KeyError", where="routes.py:98 > catalog.py:45")


def asked(second, number, status, route="/products", user=None):
    return line(second, "request", number, method="GET", route=route, status=status, ms=3, user=user)


def test_each_cause_has_its_requests_routes_and_times():
    found = causes([away(1, "a"), asked(1, "a", 503, user=1), away(5, "b"), asked(5, "b", 503, "/transfers"),
                    defect(9, "c"), asked(9, "c", 500)])
    assert found[0] == {"cause": AWAY, "requests": 2, "people": 1, "routes": ["/products", "/transfers"],
                        "first": "2026-12-28T10:00:01.000+00:00", "last": "2026-12-28T10:00:05.000+00:00"}
    assert [(one["cause"], one["requests"]) for one in found] == [(AWAY, 2), (DEFECT, 1)]


def test_requests_that_happen_together_keep_their_own_cause():
    found = causes([away(1, "a"), defect(1, "b"), asked(2, "a", 503, "/transfers"), asked(3, "b", 500)])
    assert [(one["cause"], one["routes"]) for one in found] == [(AWAY, ["/transfers"]), (DEFECT, ["/products"])]


def test_the_order_of_the_lines_does_not_matter():
    """Two copies of the service wrote two files, and someone joined them."""
    lines = [away(1, "a"), asked(1, "a", 503), away(3, "b"), asked(3, "b", 503)]
    found, = causes(reversed(lines))
    assert (found["requests"], found["first"][17:19], found["last"][17:19]) == (2, "01", "03")


def test_a_failure_without_a_reason_shows_its_status():
    found = causes([away(1, "a"), asked(1, "a", 503), asked(2, "b", 503, "/ready")])
    assert {one["cause"]: one["routes"] for one in found} == {AWAY: ["/products"], "status 503": ["/ready"]}


def test_a_person_who_tries_again_counts_once():
    lines = [part for second, user in enumerate([1, 1, 1, 2, None])
             for part in (away(second, str(second)), asked(second, str(second), 503, user=user))]
    assert [(one["requests"], one["people"]) for one in causes(lines)] == [(5, 2)]


def test_what_is_not_a_line_of_the_service_is_ignored():
    strange = ["INFO:     Started server process [7]\n", "\n", "42\n", "[]\n", '{"level": "info"}\n', '{"time": "2026-12', line(0, "started", version="1.0.0")]
    assert [one["cause"] for one in causes([*strange, defect(1, "a"), asked(1, "a", 500), *strange])] == [DEFECT]


def test_a_refusal_is_not_a_failure():
    assert causes([asked(1, "a", 409), asked(2, "b", 401), asked(3, "c", 200)]) == []


def test_the_real_log_of_a_service_without_its_database(client_without_database):
    output = io.StringIO()
    handler = logging.StreamHandler(output)
    handler.setFormatter(logs.JsonLine())
    logs.logger.addHandler(handler)
    try:
        client_without_database.get("/products", headers={"Authorization": "Bearer any"})
    finally:
        logs.logger.removeHandler(handler)
    found, = causes(output.getvalue().splitlines())
    assert "port 1 failed" in found["cause"] and (found["requests"], found["people"], found["routes"]) == (1, 0, ["/products"])
