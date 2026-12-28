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
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

from practice.check import MILESTONES, problems
from scripts import assessments, practice_contract

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "stockhouse"
DEFECTS = ROOT / "practice/defects"
OVERSELL = ROOT / "practice/m01/risks-and-unknowns/oversell.py"
FIXED = ROOT / "practice/m04/simultaneous-requests/oversell_fixed.py"
MILESTONE = re.compile(r"[0-9]+\.[0-9]+")
VARIABLE = "STOCKHOUSE_DATABASE_URL"
# Port 1 is reserved, and nothing listens on it: for the service, this is a database that is stopped.
NO_DATABASE = "postgresql+psycopg://nobody:nothing@127.0.0.1:1/none"
# Each milestone works in a schema of its own, so that no milestone sees the tables of another one.
IN_SCHEMA = "?options=-csearch_path%3D"
PASSWORD = "practice-only"
# From 0.6 on, the public password works only for whoever asks for practice.
os.environ["STOCKHOUSE_ENVIRONMENT"] = "practice"
SERVER = "import uvicorn; from app.main import create_app; uvicorn.run(create_app(), host='127.0.0.1', port=%d, log_level='warning')"


def milestones(source=SOURCE):
    """Return the milestone folders in version order, so that 0.10 comes after 0.9."""
    found = [path for path in source.iterdir() if path.is_dir() and MILESTONE.fullmatch(path.name)]
    if not found:
        raise ValueError("no milestone in " + str(source))
    return sorted(found, key=lambda path: tuple(map(int, path.name.split("."))))


def free_ports(count):
    """Keep every socket open until the end, so that no port is given twice."""
    probes = [socket.socket() for _ in range(count)]
    try:
        for probe in probes:
            probe.bind(("127.0.0.1", 0))
        return [probe.getsockname()[1] for probe in probes]
    finally:
        for probe in probes:
            probe.close()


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

    def report(self):
        """The end of the log of the server, to explain a failure."""
        if self.log.exists():
            print("".join(self.log.read_text(encoding="utf-8", errors="replace").splitlines(True)[-40:]), flush=True)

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

    def report(self):
        self.run("logs", "--tail", "40")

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
        database = kind(folder, *free_ports(1))
        try:
            database.start()
            yield database
        except Exception:
            database.report()
            raise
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


@contextmanager
def running(folder, environment, port):
    """Start the service of a milestone folder and give its address."""
    base = "http://127.0.0.1:%d" % port
    process = subprocess.Popen([sys.executable, "-c", SERVER % port], cwd=folder, env=environment,
                               stdout=subprocess.DEVNULL)  # one line for each request, from 1.0 on
    try:
        wait_until_up(process, base + "/health")
        yield base
    finally:
        process.terminate()
        process.wait(timeout=15)


def migrate(milestone, url, schema):
    """Create the tables and load the sample data twice, as a learner may do."""
    def run(address, *arguments):
        return subprocess.run([sys.executable, *arguments], cwd=milestone, env=dict(os.environ, **{VARIABLE: address}),
                              check=True, stdout=subprocess.PIPE, text=True).stdout.strip()

    run(url, "tools/sql.py", "CREATE SCHEMA " + schema)
    address = url + IN_SCHEMA + schema
    run(address, "-m", "alembic", "upgrade", "head")
    run(address, "-m", "alembic", "check")
    expect(milestone.name + " loads the sample data once",
           [run(address, "-m", "app.seed").startswith("0 ") for _ in range(2)], [False, True])


def states_of(milestone, url):
    """The environment of the service for each state of the database that the checker knows."""
    schema = "m" + milestone.name.replace(".", "_")
    migrated = (milestone / "alembic.ini").exists()
    addresses = {"running": url + IN_SCHEMA + schema if migrated else url,
                 "empty": url + IN_SCHEMA + "nothing", "stopped": NO_DATABASE}
    if migrated:
        migrate(milestone, url, schema)
    return {state: dict(os.environ, **{VARIABLE: addresses[state]}) for state in MILESTONES[milestone.name][1]}


def check(milestone, database, url, states):
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                   cwd=milestone, env=dict(os.environ, **{VARIABLE: url}), check=True)
    name, environment = milestone.name, states["running"]
    with running(milestone, environment, *free_ports(1)) as base:
        status, body = call(base + "/health")
        expect(name + " starts and reports its version",
               (status, body["version"].startswith(name + ".")), (200, True))
        expect(name + " is accepted by the checker", problems(name, base), [])
        database.stop()
        try:
            expect(name + " is alive and not ready without the database", problems(name, base, "stopped"), [])
        finally:
            database.start()
        expect(name + " is ready again without a restart", call(base + "/ready")[0], 200)


def read_defects(milestone):
    return json.loads((DEFECTS / (milestone.name + ".json")).read_text(encoding="utf-8"))["defects"]


def plant(milestone, defect, folder):
    """Copy the milestone with one wrong piece of text, which must exist exactly once."""
    shutil.copytree(milestone, folder, ignore=shutil.ignore_patterns("__pycache__"))
    path = folder / defect["file"]
    text = path.read_text(encoding="utf-8")
    if text.count(defect["old"]) != 1:
        raise ValueError("%s, %s: the text to replace must appear once" % (milestone.name, defect["name"]))
    path.write_text(text.replace(defect["old"], defect["new"]), encoding="utf-8")


def judge(milestone, url):
    """The suite of the milestone must notice every defect of its tools/defects.json. The first run has no defect."""
    environment = dict(os.environ, **{VARIABLE: url})
    done = subprocess.run([sys.executable, "tools/judge.py"], cwd=milestone, env=environment, stdout=subprocess.PIPE, text=True)
    print(done.stdout, end="", flush=True)
    expect(milestone.name + " has a suite that notices every planted defect", done.returncode, 0)


def check_defects(milestone, states):
    """The checker must reject each planted defect, for the expected reason and no other."""
    cases = [(defect, state) for defect in read_defects(milestone) for state in states if state in defect]

    def found(case, port):
        defect, state = case
        with workspace() as folder:
            plant(milestone, defect, folder / "copy")
            with running(folder / "copy", states[state], port) as base:
                return problems(milestone.name, base, state)

    with ThreadPoolExecutor(max_workers=4) as pool:
        for (defect, state), result in zip(cases, pool.map(found, cases, free_ports(len(cases)))):
            expect("%s defect, database %s: %s" % (milestone.name, state, defect["name"]), result, defect[state])


class Delivery:
    """A clean copy of a milestone, started with its own Compose file, as docs/delivery.md says."""

    def __init__(self, folder, file, version, port, database_port):
        self.folder, self.base = folder, "http://127.0.0.1:%d" % port
        self.command = ["docker", "compose", "--project-name", "stockhouse-smoke-%d" % port, "--file", file]
        extra = os.environ.get("STOCKHOUSE_SMOKE_COMPOSE")  # for a machine whose network needs its own certificates
        if extra and file == "compose.yaml":
            self.command += ["--file", extra]
        self.environment = dict(os.environ, STOCKHOUSE_VERSION=version, STOCKHOUSE_PORT=str(port),
                                STOCKHOUSE_DB_PORT=str(database_port))

    def run(self, *arguments, check=True, **options):
        return subprocess.run(self.command + list(arguments), cwd=self.folder, env=self.environment, check=check, text=True, **options)

    def output(self, *arguments):
        done = self.run(*arguments, check=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return done.returncode, done.stdout.strip()


@contextmanager
def delivered(folder, file, version, *start):
    delivery = Delivery(folder, file, version, *free_ports(2))
    try:
        delivery.run("up", "--detach", "--wait", *start)
        yield delivery
    except subprocess.CalledProcessError:
        delivery.run("logs", check=False)
        raise
    finally:
        delivery.run("down", "--volumes")


def check_delivery(milestone):
    """One command from a clean copy, and then the same image with the strict rules of the shop."""
    name, version = milestone.name, "smoke-" + uuid.uuid4().hex[:8]
    with workspace() as folder:
        copy = folder / "copy"
        shutil.copytree(milestone, copy, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "secrets"))
        try:
            with delivered(copy, "compose.yaml", version, "--build") as practice:
                practice.run("run", "--rm", "api", "python", "-m", "app.seed")
                expect(name + " starts with one command and is accepted by the checker", problems(name, practice.base), [])
                expect(name + " does not run as root", practice.output("exec", "-T", "api", "id", "-u"), (0, "10001"))
                files = practice.output("exec", "-T", "api", "ls", "-A")[1].split()
                expect(name + " has only what the service needs in its image", files,
                       ["alembic.ini", "app", "migrations", "requirements"])
            subprocess.run([sys.executable, "tools/new_secrets.py"], cwd=copy, check=True)
            with delivered(copy, "compose.shop.yaml", version) as shop:
                expect(name + " is ready with the settings of the shop", call(shop.base + "/ready")[0], 200)
                expect(name + " refuses the sample people in the shop",
                       shop.output("run", "--rm", "api", "python", "-m", "app.seed")[0] != 0, True)
                expect(name + " refuses the public password in the shop",
                       shop.output("run", "--rm", "--env", "STOCKHOUSE_DATABASE_URL_FILE=", "--env",
                                   VARIABLE + "=postgresql+psycopg://stockhouse:%s@database/stockhouse" % PASSWORD, "api")[0] != 0, True)
        finally:
            subprocess.run(["docker", "image", "rm", "--force", "stockhouse:" + version], check=False, stdout=subprocess.DEVNULL)


def check_oversell(url):
    """The experiment of M01 must sell units that do not exist, the one of M04 must not, and no table stays behind."""
    environment = dict(os.environ, **{VARIABLE: url})

    def numbers(script):
        printed = subprocess.run([sys.executable, str(script)], env=environment, check=True,
                                 stdout=subprocess.PIPE, text=True).stdout
        return dict(re.findall(r"^([a-z ]+): +(-?\d+)$", printed, re.M))

    expect("M01 experiment sells units that do not exist", int(numbers(OVERSELL)["sold without stock"]) > 0, True)
    fixed = numbers(FIXED)
    expect("M04 experiment sells only what exists",
           (fixed["sales accepted"], fixed["sold without stock"], fixed["balance in the table"]), ("5", "0", "0"))
    table = subprocess.run([sys.executable, "tools/sql.py", "SELECT to_regclass('oversell_experiment') IS NULL AS gone"],
                           cwd=SOURCE / "0.2", env=environment, check=True, stdout=subprocess.PIPE, text=True).stdout
    expect("the experiments leave no table behind", "True" in table, True)


def check_exercises(url, everything):
    """The answers of M09 and M11 pass and their starts do not. One system is enough for the planted defects."""
    os.environ[VARIABLE] = url
    try:
        for label, found, expected, printed in practice_contract.prove(defects=everything):
            if found != expected:
                print(printed)
            expect(label, found, expected)
        quizzes = [record for record in assessments.read_all()["quizzes"] if "check" in record]
        for number, record in enumerate(quizzes):
            expect(record["id"] + " has the right answer", assessments.check_errors(record, url, number), [])
    finally:
        del os.environ[VARIABLE]


def main(arguments):
    kinds = {"compose": Compose, "native": Native}
    if len(arguments) != 1 or arguments[0] not in kinds:
        raise SystemExit(__doc__)
    found = milestones()
    with disposable(kinds[arguments[0]]) as database:
        url = "postgresql+psycopg://stockhouse:%s@127.0.0.1:%d/%s" % (PASSWORD, database.port, database.name)
        check_oversell(url)
        for milestone in found:
            states = states_of(milestone, url)
            check(milestone, database, url, states)
            if "empty" in states:
                with running(milestone, states["empty"], *free_ports(1)) as base:
                    expect(milestone.name + " waits for its migrations", problems(milestone.name, base, "empty"), [])
            check_defects(milestone, states)
            # One system is enough to judge the tests. Both systems run them.
            if arguments[0] == "compose" and (milestone / "tools/judge.py").exists():
                judge(milestone, url)
            if arguments[0] == "compose" and (milestone / "Dockerfile").exists():
                check_delivery(milestone)
        check_exercises(url, arguments[0] == "compose")
    print("Project smoke: %d milestone(s) passed with %s PostgreSQL." % (len(found), arguments[0]))


if __name__ == "__main__":
    main(sys.argv[1:])
