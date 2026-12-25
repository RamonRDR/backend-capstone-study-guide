"""Start the sample project, use it over HTTP, restart it and check what it promises.

Standard library only; the server listens on the local machine and the data is temporary.
"""
import json
import tempfile
import threading
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path

from sample.app import create_server


@contextmanager
def running(database):
    server = create_server(database)
    thread = threading.Thread(target=server.serve_forever)
    thread.start()
    try:
        yield "http://127.0.0.1:%d/items" % server.server_port
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def call(url, body=None):
    """Return the status and the decoded JSON body, also for an error status."""
    data = None if body is None else json.dumps(body).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=10) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        with error:
            return error.code, json.load(error)


def expect(label, actual, expected):
    if actual != expected:
        raise AssertionError("%s: expected %r, got %r" % (label, expected, actual))
    print("ok  " + label)


def run():
    item = {"sku": "BOX-1", "quantity": 3}
    with tempfile.TemporaryDirectory() as folder:
        database = str(Path(folder) / "items.db")
        with running(database) as url:
            expect("a new project has no items", call(url), (200, []))
            expect("a valid item is stored", call(url, item), (201, item))
            expect("a repeated item is refused", call(url, item)[0], 409)
            expect("an invalid quantity is refused", call(url, {"sku": "BOX-2", "quantity": -1})[0], 422)
        with running(database) as url:
            expect("the data survives a restart", call(url), (200, [item]))


if __name__ == "__main__":
    run()
    print("Project smoke: 5 checks passed.")
