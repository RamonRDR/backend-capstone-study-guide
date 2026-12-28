"""The reference consumer accepts the guide and refuses everything that was not approved."""
import contextlib
import copy
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import consumer
from scripts.assessments import COUNTS
from scripts.validate import ROOT, tracked_regular_files

MANIFEST = "curriculum/manifest.json"
# Git for Windows refuses to write unsafe paths by itself. The tests need them in a commit.
OPTIONS = ("-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "core.autocrlf=false",
           "-c", "commit.gpgsign=false", "-c", "core.protectNTFS=false")


def git(repository, *arguments, text=None):
    return subprocess.run(["git", "-C", str(repository), *OPTIONS, *arguments], check=True,
                          capture_output=True, text=True, input=text).stdout.strip()


def commit(repository, message):
    git(repository, "commit", "-q", "--allow-empty", "-m", message)
    return git(repository, "rev-parse", "HEAD")


class ConsumerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Commit the frozen files of the working tree in a repository of their own."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.repository = Path(folder.name) / "guide"
        cls.repository.mkdir()
        git(cls.repository, "init", "-q")
        frozen = tuple(consumer.parse_json(consumer.trusted(consumer.CONTRACT))["frozenPaths"])
        paths, errors = tracked_regular_files(ROOT)
        assert not errors, errors
        for name, path in paths.items():
            if name.split("/")[0] in frozen:
                target = cls.repository / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))
        git(cls.repository, "add", "-A")
        cls.first = commit(cls.repository, "first")
        cls.second = commit(cls.repository, "second")
        cls.lock = consumer.make_lock(cls.repository, cls.first)
        cls.files = consumer.check(cls.repository, cls.lock)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = Path(folder.name) / "store"

    def refused(self, message, function, *arguments):
        with self.assertRaisesRegex(consumer.Refused, message):
            function(*arguments)

    def commit_entry(self, mode, blob, path):
        """Return a commit with one more entry in the tree, without a file on the disk."""
        git(self.repository, "read-tree", self.first)
        self.addCleanup(git, self.repository, "read-tree", self.first)
        git(self.repository, "update-index", "--add", "--cacheinfo", f"{mode},{blob},{path}")
        tree = git(self.repository, "write-tree")
        return git(self.repository, "commit-tree", tree, "-m", "entry")

    # The approved commit

    def test_the_approved_commit_is_accepted(self):
        self.assertEqual(self.files.keys(), self.lock["files"].keys())
        self.assertIn(MANIFEST, self.files)
        self.assertNotIn("README.md", self.files)

    def test_the_contract_names_the_real_data_files(self):
        contract = json.loads(consumer.trusted(consumer.CONTRACT))
        self.assertEqual(sorted(contract["assessments"]), sorted(f"assessments/{kind}.json" for kind in COUNTS))
        self.assertEqual({path.split("/")[0] for path in self.files}, set(contract["frozenPaths"]))

    def test_only_a_full_commit_id_is_accepted(self):
        for name in ("main", "HEAD", self.first[:12], self.first.upper(), "--all", None):
            with self.subTest(name=name):
                self.refused("full SHA", consumer.make_lock, self.repository, name)
        self.refused("not a commit", consumer.make_lock, self.repository, self.lock["tree"])
        self.refused("failed", consumer.make_lock, self.repository, "0" * 40)

    # The lock

    def test_a_damaged_lock_is_refused(self):
        def changed(**values):
            return {**self.lock, **values}
        path = next(iter(self.lock["files"]))
        entry = self.lock["files"][path]
        cases = {
            "missing or unknown fields": [[], changed(branch="main"),
                                          {k: v for k, v in self.lock.items() if k != "tree"}],
            "unknown lock version": [changed(lockVersion=2), changed(lockVersion=True)],
            "another guide": [changed(guide="python")],
            "full SHAs": [changed(commit="main"), changed(tree=None)],
            "no files": [changed(files={}), changed(files=[])],
            "invalid entry": [changed(files={"../secret": entry}),
                              changed(files={path: {**entry, "size": "1"}}),
                              changed(files={path: {**entry, "sha256": "0"}})],
        }
        for message, locks in cases.items():
            for lock in locks:
                with self.subTest(message=message):
                    self.refused(message, consumer.check_lock, lock)

    def test_another_tree_is_refused(self):
        self.refused("tree is not the approved", consumer.check, self.repository,
                     {**self.lock, "tree": "0" * 40})

    # The files

    def test_missing_extra_and_changed_files_are_refused(self):
        files = dict(self.files)
        content = files.pop(MANIFEST)
        self.refused("missing or extra", consumer.check_files, self.lock, files)
        self.refused("missing or extra", consumer.check_files, self.lock,
                     {**self.files, "modules/new.md": b"new"})
        self.refused("not the approved one", consumer.check_files, self.lock,
                     {**self.files, MANIFEST: content + b" "})

    def test_links_and_submodules_are_refused(self):
        blob = git(self.repository, "hash-object", "-w", "--stdin", text="../../secret")
        for mode, target in (("120000", blob), ("160000", self.first)):
            with self.subTest(mode=mode):
                self.refused("only regular files", consumer.make_lock, self.repository,
                             self.commit_entry(mode, target, "modules/link"))

    def test_unsafe_paths_are_refused(self):
        blob = git(self.repository, "hash-object", "-w", "--stdin", text="x")
        for path, message in (("modules/con.md", "unsafe path"), ("modules/a b.md", "unsafe path"),
                              ("modules/a:b.md", "unsafe path"), ("modules/extra.", "unsafe path"),
                              ("modules/m99./README.md", "unsafe path"),
                              ("modules/" + "a" * 143, "unsafe path"),
                              ("Modules/M00/ANSWERS/readme.md", None),
                              ("modules/M00/answers/README.md", "capital letters"),
                              ("modules/M00/extra.txt", "capital letters"),
                              ("modules/M00", "capital letters")):
            with self.subTest(path=path):
                found = self.commit_entry("100644", blob, path)
                if message:
                    self.refused(message, consumer.make_lock, self.repository, found)
                else:
                    # A folder outside the frozen paths is never read.
                    self.assertEqual(consumer.make_lock(self.repository, found)["files"],
                                     self.lock["files"])
        for path in ("../a", "/a", "a//b", "a/./b", "a\\b", ".git/config", "a/.GIT/b", ""):
            with self.subTest(path=path):
                self.assertTrue(consumer.path_error(path))
        self.assertFalse(consumer.path_error("modules/" + "a" * 142))

    def test_large_snapshots_are_refused_before_the_content_is_read(self):
        largest = max(entry["size"] for entry in self.lock["files"].values())
        total = sum(entry["size"] for entry in self.lock["files"].values())
        for name, limit, message in (("MAX_FILE_BYTES", largest, "missing or too large"),
                                     ("MAX_TOTAL_BYTES", total, "too large together"),
                                     ("MAX_FILES", len(self.lock["files"]), "too many files")):
            with self.subTest(name=name):
                with mock.patch.object(consumer, name, limit):
                    consumer.read_blobs(self.repository, self.first)
                with (mock.patch.object(consumer, name, limit - 1),
                      mock.patch.object(consumer.subprocess, "run", wraps=subprocess.run) as run):
                    self.refused(message, consumer.read_blobs, self.repository, self.first)
                commands = [call.args[0] for call in run.call_args_list]
                self.assertFalse(any("cat-file" in command for command in commands))

    # The content

    def change_json(self, path, change):
        data = json.loads(self.files[path])
        change(data)
        return {**self.files, path: json.dumps(data).encode("utf-8")}

    def change_page(self, path, old, new):
        self.assertIn(old, self.files[path])
        return {**self.files, path: self.files[path].replace(old, new, 1)}

    def test_invalid_data_is_refused(self):
        def quiz(data):
            data[0]["answer"] = "Z"

        def missing_language(data):
            del data[0]["answer"]["es"]

        cases = [
            ("contract is not the one", self.change_json(
                consumer.CONTRACT, lambda d: d.update(schemaVersion=2))),
            ("contract is not the one", self.change_json(
                consumer.CONTRACT, lambda d: d.update(schemaVersion=True))),
            ("schema is not the one", self.change_json(
                "schemas/curriculum-manifest.schema.json", lambda d: d.update(title="Other"))),
            ("invalid content", self.change_json(
                MANIFEST, lambda d: d["modules"][0]["entries"].reverse())),
            ("invalid content", self.change_json(MANIFEST, lambda d: d.update(extra=1))),
            ("invalid content", self.change_json("assessments/quizzes.json", quiz)),
            ("invalid content", self.change_json("assessments/questions.json", missing_language)),
            ("invalid content", self.change_page("modules/m00/running-the-first-milestone/README.es.md", b"\n```\n", b"\n# more\n```\n")),
            ("three backticks", self.change_page("modules/m00/running-the-first-milestone/README.es.md", b"\n```\n", b"\n```\n\n~~~bash\nls\n~~~\n")),
            ("three backticks", self.change_page("modules/m00/answers/README.pt-BR.md", b"\n```\n", b"\n```\n\n~~~bash\nls\n~~~\n")),
            ("three backticks", self.change_page("reference/api-conventions/README.md", b"\n```\n", b"\n```\n\n~~~bash\nls\n~~~\n")),
            ("three backticks", self.change_page("projects/supplier-registry/solution/README.es.md", b"\n```\n", b"\n```\n\n~~~bash\nls\n~~~\n")),
            ("invalid content", self.change_page("reference/api-conventions/README.md", b"**Caution:** ", b"")),
            ("invalid content", self.change_page("projects/supplier-registry/README.md", b"## Rubric", b"## Other")),
            ("differs from the data", self.change_page("quizzes/junior/README.md", b"## Question 1\n", b"## Question one\n")),
            ("differs from the data", {k: v for k, v in self.files.items() if k != "challenges/answers/README.es.md"}),
            ("differs from the data", {k: v for k, v in self.files.items() if k != "practice/m11/the-same-code-twice/answer/app/catalog.py"}),
            ("unknown exercise", {k: v for k, v in self.files.items() if k != "practice/m11/the-same-code-twice/exercise.json"}),
            ("is not equal to the file", self.change_page("practice/m09/low-stock-report/answer/queries/what-to-buy.sql", b"SELECT", b"select")),
            ("invalid data", {**self.files, MANIFEST: b"{"}),
            ("invalid data", {**self.files, MANIFEST: b"\xff"}),
            ("invalid data", {**self.files, MANIFEST: b'{"status": 1, "status": 2}'}),
            ("invalid data", {**self.files, "assessments/mocks.json": b"[NaN]"}),
            ("invalid data", {k: v for k, v in self.files.items() if k != MANIFEST}),
        ]
        for message, files in cases:
            with self.subTest(message=message):
                self.refused(message, consumer.check_content, files)

    def test_nothing_of_the_snapshot_is_executed(self):
        """A Python file of the snapshot is only text: this one would stop the program."""
        path = "practice/check.py"
        consumer.check_content({**self.files, path: self.files[path] + b"raise SystemExit('executed')\n"})

    # The store

    def test_activate_and_rollback(self):
        second = consumer.make_lock(self.repository, self.second)
        self.assertEqual(consumer.activate(self.repository, self.lock, self.store),
                         {"active": self.first, "previous": None})
        self.refused("no previous", consumer.rollback, self.store)
        self.assertEqual(consumer.activate(self.repository, second, self.store),
                         {"active": self.second, "previous": self.first})
        self.assertEqual(consumer.activate(self.repository, second, self.store),
                         {"active": self.second, "previous": self.first})
        self.assertEqual(consumer.rollback(self.store),
                         {"active": self.first, "previous": self.second})
        self.assertEqual((self.store / self.first / MANIFEST).read_bytes(), self.files[MANIFEST])

    def test_a_refused_update_keeps_the_active_snapshot(self):
        consumer.activate(self.repository, self.lock, self.store)
        before = (self.store / "state.json").read_bytes()
        bad = copy.deepcopy(consumer.make_lock(self.repository, self.second))
        bad["files"][MANIFEST]["sha256"] = "0" * 64
        self.refused("not the approved one", consumer.activate, self.repository, bad, self.store)
        self.assertEqual((self.store / "state.json").read_bytes(), before)
        self.assertFalse((self.store / self.second).exists())

    def test_a_damaged_previous_snapshot_is_not_restored(self):
        consumer.activate(self.repository, self.lock, self.store)
        consumer.activate(self.repository, consumer.make_lock(self.repository, self.second),
                          self.store)
        (self.store / self.first / MANIFEST).write_bytes(b"{}")
        self.refused("not the approved one", consumer.rollback, self.store)
        shutil.rmtree(self.store / self.first)
        self.refused("missing or extra", consumer.rollback, self.store)
        self.assertEqual(consumer.read_state(self.store)["active"], self.second)
        (self.store / "state.json").write_text('{"active": "main"}', encoding="utf-8")
        self.refused("damaged", consumer.rollback, self.store)

    def test_the_command_line(self):
        def run(*arguments):
            output, errors = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                code = consumer.main([str(a) for a in arguments])
            return code, output.getvalue(), errors.getvalue()

        self.store.mkdir()
        code, output, _ = run("lock", self.repository, self.first)
        self.assertEqual((code, json.loads(output)), (0, self.lock))
        path = self.store / "lock.json"
        path.write_text(output, encoding="utf-8")
        code, output, _ = run("check", self.repository, path)
        self.assertEqual(code, 0)
        self.assertIn(self.first, output)
        self.assertEqual(run("lock", self.repository, "main")[0], 1)
        path.write_text("{", encoding="utf-8")
        self.assertIn("Refused", run("check", self.repository, path)[2])


if __name__ == "__main__":
    unittest.main()
