"""The checker of the milestones, against small fake services."""
import io
import json
import tempfile
import threading
import unittest
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from practice.check import MILESTONES, Client, main, problems
from scripts.project_smoke import SOURCE, milestones, plant, read_defects
from scripts.validate import unpinned_actions


def good(database=True):
    return {
        "/health": (200, {"status": "ok", "version": "0.1.0"}),
        "/ready": (200, {"status": "ready"}) if database else (503, {"status": "database unavailable"}),
        "/openapi.json": (200, {"info": {"version": "0.1.0"}, "paths": {
            "/health": {"get": {"responses": {"200": {}}}},
            "/ready": {"get": {"responses": {"200": {}, "503": {}}}}}}),
    }


@contextmanager
def serving(answers):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            status, body = answers.get(self.path, (404, {}))
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *arguments):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever)
    thread.start()
    try:
        yield "http://127.0.0.1:%d" % server.server_port
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


class CheckerTests(unittest.TestCase):
    def found(self, answers, database="running"):
        with serving(answers) as url:
            return problems("0.1", url, database)

    def test_a_correct_service_is_accepted(self):
        self.assertEqual(self.found(good()), [])
        self.assertEqual(self.found(good(database=False), "stopped"), [])

    def test_the_state_of_the_database_matters(self):
        self.assertEqual(self.found(good(), "stopped"), ["GET /ready: expected 503, got 200"])
        self.assertEqual(self.found(good(database=False)), ["GET /ready: expected 200, got 503"])

    def test_an_empty_database_is_a_state_of_its_own_from_0_2_on(self):
        answers = good()
        answers["/health"][1]["version"] = answers["/openapi.json"][1]["info"]["version"] = "0.2.0"
        answers["/ready"] = (503, {"status": "database not migrated"})
        with serving(answers) as url:
            self.assertEqual(problems("0.2", url, "empty"), [])
            self.assertEqual(problems("0.2", url, "stopped"), ['GET /ready: expected "status": "database unavailable"'])
            with self.assertRaises(ValueError):
                problems("0.1", url, "empty")

    def test_wrong_bodies_are_reported(self):
        for path, body, expected in (
                ("/health", b"alive", 'GET /health: expected "status": "ok"'),
                ("/health", ["ok"], 'GET /health: expected "status": "ok"'),
                ("/ready", {}, 'GET /ready: the "status" of the body does not match the code 200'),
                ("/openapi.json", b"", "GET /openapi.json: the contract is missing"),
                ("/openapi.json", {"info": {"version": "0.1.0"}, "paths": []}, "GET /openapi.json: GET /health is missing or has no map of responses")):
            with self.subTest(path=path, body=body):
                self.assertIn(expected, self.found(dict(good(), **{path: (200, body)})))

    def test_malformed_responses_are_a_problem_and_not_a_crash(self):
        for responses in (200, "200 503", ["200", "503"], None):
            answers = good()
            answers["/openapi.json"][1]["paths"]["/ready"]["get"]["responses"] = responses
            with self.subTest(responses=responses):
                self.assertEqual(self.found(answers),
                                 ["GET /openapi.json: GET /ready is missing or has no map of responses"])

    def test_no_service_is_one_problem(self):
        with serving({}) as url:
            pass
        self.assertEqual(problems("0.1", url), ["no answer from %s/health: ConnectionRefusedError" % url])

    def test_only_this_machine_is_accepted(self):
        for url in ("http://example.com", "https://127.0.0.1:8000", "127.0.0.1:8000", "http://127.0.0.1:8000/api",
                    "http://localhost@example.com"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                Client(url)

    def test_exit_code_and_report(self):
        for answers, failed, last in ((good(), False, "0 problem(s)."), (good(database=False), True, "1 problem(s).")):
            output = io.StringIO()
            with serving(answers) as url, redirect_stdout(output):
                self.assertEqual(main(["0.1", "--url", url]), failed)
            self.assertTrue(output.getvalue().endswith("Milestone 0.1, database running: %s\n" % last))
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["0.1", "--url", "http://example.com"])


class DeliveryTests(unittest.TestCase):
    """The milestones that build an image are complete projects, with their own packages and workflows."""

    def test_the_copies_of_the_locked_packages_are_equal(self):
        delivered = [milestone for milestone in milestones() if (milestone / "Dockerfile").exists()]
        self.assertEqual([path.name for path in delivered], ["0.6", "1.0"])
        shared = {path.name: path.read_bytes() for path in (SOURCE / "requirements").iterdir()}
        for milestone in delivered:
            with self.subTest(milestone=milestone.name):
                self.assertEqual({path.name: path.read_bytes() for path in (milestone / "requirements").iterdir()}, shared)

    def test_their_workflows_use_pinned_actions(self):
        workflows = list(SOURCE.glob("*/.github/workflows/*.yml"))
        self.assertEqual(len(workflows), 4)
        for path in workflows:
            with self.subTest(path=str(path)):
                self.assertEqual(unpinned_actions(path.read_text(encoding="utf-8")), [])


class DefectTests(unittest.TestCase):
    def test_every_milestone_has_a_check_and_planted_defects(self):
        self.assertEqual([path.name for path in milestones()], list(MILESTONES))
        for milestone in milestones():
            defects = read_defects(milestone)
            self.assertEqual(len({defect["name"] for defect in defects}), len(defects))
            for defect in defects:
                with self.subTest(milestone=milestone.name, defect=defect["name"]), \
                        tempfile.TemporaryDirectory() as folder:
                    self.assertTrue(any(defect.get(state) for state in MILESTONES[milestone.name][1]))
                    copy = Path(folder) / "copy"
                    plant(milestone, defect, copy)
                    compile((copy / defect["file"]).read_text(encoding="utf-8"), defect["file"], "exec")

    def test_a_defect_that_no_longer_fits_is_an_error(self):
        with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(ValueError, "must appear once"):
            plant(SOURCE / "0.1", {"name": "x", "file": "app/main.py", "old": "no such text", "new": ""}, Path(folder) / "copy")


if __name__ == "__main__":
    unittest.main()
