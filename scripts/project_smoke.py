"""Test and run every Stockhouse milestone with a disposable PostgreSQL.

Usage: python -m scripts.project_smoke compose|native

`compose` starts stockhouse/compose.yaml, as a learner with Docker does. `native` creates a
temporary cluster with the PostgreSQL programs of this machine, as a learner without Docker does.
This script uses the standard library only; the milestones need stockhouse/requirements/dev.txt.
"""
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "stockhouse"
MILESTONE = re.compile(r"[0-9]+\.[0-9]+")
VARIABLE = "STOCKHOUSE_DATABASE_URL"
PASSWORD = "practice-only"
SERVER = "import uvicorn; from app.main import create_app; uvicorn.run(create_app(), host='127.0.0.1', port=%d, log_level='warning')"


def milestones(source=SOURCE):
    """Return the milestone folders in version order, so that 0.10 comes after 0.9."""
    found = [path for path in source.iterdir() if path.is_dir() and MILESTONE.fullmatch(path.name)]
    if not found:
        raise ValueError("no milestone in " + str(source))
    return sorted(found, key=lambda path: tuple(map(int, path.name.split("."))))


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def program(name, environment=os.environ):
    """Find a PostgreSQL program: PGBIN first, then the PATH, then the Debian and Ubuntu folder."""
    suffix = ".exe" if os.name == "nt" else ""
    if environment.get("PGBIN"):
        return str(Path(environment["PGBIN"]) / (name + suffix))
    found = shutil.which(name)
    if found:
        return found
    versions = sorted(Path("/usr/lib/postgresql").glob("*/bin/" + name), key=lambda path: int(path.parts[-3]))
    if not versions:
        raise FileNotFoundError(name + ": install PostgreSQL or set PGBIN to its bin folder")
    return str(versions[-1])


class Native:
    def __init__(self, folder, port):
        self.data, self.log, self.port = folder / "data", folder / "server.log", port
        secret = folder / "password"
        secret.write_text(PASSWORD, encoding="ascii")
        subprocess.run([program("initdb"), "--pgdata", str(self.data), "--username", "stockhouse",
                        "--pwfile", str(secret), "--auth", "scram-sha-256", "--encoding", "UTF8", "--locale", "C"],
                       check=True, stdout=subprocess.DEVNULL)
        self.name = "postgres"

    def start(self):
        options = "-p %d -c listen_addresses=127.0.0.1" % self.port
        if os.name != "nt":
            options += " -c unix_socket_directories="
        # The server keeps the inherited handles, so it must not receive a pipe that someone waits on.
        subprocess.run([program("pg_ctl"), "start", "--pgdata", str(self.data), "--log", str(self.log),
                        "--options", options, "--wait"], check=True, stdout=subprocess.DEVNULL)

    def stop(self):
        subprocess.run([program("pg_ctl"), "stop", "--pgdata", str(self.data), "--mode", "fast", "--wait"],
                       check=True, stdout=subprocess.DEVNULL)

    def remove(self):
        if (self.data / "postmaster.pid").exists():
            self.stop()


class Compose:
    def __init__(self, folder, port):
        self.port, self.name = port, "stockhouse"
        # A project name of its own never touches the volume of someone who is studying.
        self.command = ["docker", "compose", "--project-name", "stockhouse-smoke-%d" % port,
                        "--file", str(SOURCE / "compose.yaml")]
        self.environment = dict(os.environ, STOCKHOUSE_DB_PORT=str(port))

    def run(self, *arguments):
        subprocess.run(self.command + list(arguments), check=True, env=self.environment)

    def start(self):
        self.run("up", "--detach", "--wait", "--quiet-pull")

    def stop(self):
        self.run("stop")

    def remove(self):
        self.run("down", "--volumes")


@contextmanager
def workspace():
    """A temporary folder that PostgreSQL can read.

    On Windows, tempfile gives access only to the owner. When an administrator runs initdb, it
    drops that privilege and can no longer open the folder. A plain folder inherits the access of the user.
    """
    if os.name != "nt":
        with tempfile.TemporaryDirectory() as folder:
            yield Path(folder)
        return
    folder = Path(tempfile.gettempdir()) / ("stockhouse-smoke-" + uuid.uuid4().hex)
    folder.mkdir()
    try:
        yield folder
    finally:
        shutil.rmtree(folder)


@contextmanager
def disposable(kind):
    with workspace() as folder:
        database = kind(folder, free_port())
        try:
            database.start()
            yield database
        finally:
            database.remove()


def call(url):
    """Return the status and the decoded JSON body, also for an error status."""
    try:
        with urllib.request.urlopen(url, timeout=15) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        with error:
            return error.code, json.load(error)


def wait_until_up(process, url, seconds=30):
    limit = time.monotonic() + seconds
    while True:
        if process.poll() is not None:
            raise AssertionError("the service stopped with code %d" % process.returncode)
        try:
            return call(url)
        except OSError:
            if time.monotonic() > limit:
                raise
            time.sleep(0.2)


def expect(label, actual, expected):
    if actual != expected:
        raise AssertionError("%s: expected %r, got %r" % (label, expected, actual))
    print("ok  " + label, flush=True)


def check(milestone, database):
    url = "postgresql+psycopg://stockhouse:%s@127.0.0.1:%d/%s" % (PASSWORD, database.port, database.name)
    environment = dict(os.environ, **{VARIABLE: url})
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                   cwd=milestone, env=environment, check=True)
    port = free_port()
    base = "http://127.0.0.1:%d" % port
    process = subprocess.Popen([sys.executable, "-c", SERVER % port], cwd=milestone, env=environment)
    try:
        status, body = wait_until_up(process, base + "/health")
        expect(milestone.name + " starts and reports its version",
               (status, body["version"].startswith(milestone.name + ".")), (200, True))
        expect(milestone.name + " is ready with the database", call(base + "/ready")[0], 200)
        database.stop()
        try:
            expect(milestone.name + " is alive without the database", call(base + "/health")[0], 200)
            expect(milestone.name + " is not ready without the database", call(base + "/ready")[0], 503)
        finally:
            database.start()
        expect(milestone.name + " is ready again without a restart", call(base + "/ready")[0], 200)
    finally:
        process.terminate()
        process.wait(timeout=15)


def main(arguments):
    kinds = {"compose": Compose, "native": Native}
    if len(arguments) != 1 or arguments[0] not in kinds:
        raise SystemExit(__doc__)
    found = milestones()
    with disposable(kinds[arguments[0]]) as database:
        for milestone in found:
            check(milestone, database)
    print("Project smoke: %d milestone(s) passed with %s PostgreSQL." % (len(found), arguments[0]))


if __name__ == "__main__":
    main(sys.argv[1:])
