"""The exercises of M09 and M11: their shape, and the tool that starts and checks them. No test here needs PostgreSQL."""
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from practice import exercise
from scripts.practice_contract import cases, shape_errors

LAMP = "m11/a-lamp"
PLAN = "m09/a-plan"


class ShapeTests(unittest.TestCase):
    def test_every_exercise(self):
        self.assertTrue(exercise.exercises())
        for name in exercise.exercises():
            with self.subTest(name=name):
                self.assertEqual(shape_errors(name), [])


class ToolTests(unittest.TestCase):
    """A small practice folder of its own: one exercise with code and one with documents."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.practice, milestones = self.root / "practice", self.root / "stockhouse"
        self.write(milestones / "1.0/app/lamp.py", "ON = True\n")
        self.write(milestones / "1.0/app/old.py", "")
        self.write(milestones / "1.0/tests/conftest.py", "")
        self.data = {"milestone": "1.0", "remove": ["app/old.py"], "startProblems": ["test_on"],
                     "defects": [{"name": "off", "file": "app/lamp.py", "old": "ON = 1", "new": "ON = 0", "fails": ["test_on"]}]}
        self.write(self.practice / LAMP / "start/app/lamp.py", "# Wrong on purpose.\nON = False\n")
        self.write(self.practice / LAMP / "answer/app/lamp.py", "ON = 1\n")
        self.write(self.practice / LAMP / "checks/test_lamp.py", "")
        self.write(self.practice / PLAN / "start/plan.md", "# Plan\n\nTODO\n")
        self.write(self.practice / PLAN / "answer/plan.md", "# Plan\n\nDone.\n")
        self.write(self.practice / PLAN / "exercise.json", json.dumps({"startProblems": ["plan.md: still has TODO"]}))
        self.save()
        for name, value in (("exercise.PRACTICE", self.practice), ("exercise.MILESTONES", milestones)):
            patcher = patch("practice." + name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = patch("scripts.practice_contract.MILESTONES", milestones)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def save(self, **changes):
        self.write(self.practice / LAMP / "exercise.json", json.dumps(dict(self.data, **changes)))

    def run_tool(self, *arguments):
        with redirect_stdout(StringIO()) as printed:
            code = exercise.main([str(argument) for argument in arguments])
        return code, printed.getvalue()

    def test_start_makes_the_project_and_never_replaces_a_folder(self):
        target = self.root / "work"
        self.assertEqual(self.run_tool("start", LAMP, target)[0], 0)
        self.assertEqual((target / "app/lamp.py").read_text(encoding="utf-8"), "# Wrong on purpose.\nON = False\n")
        self.assertFalse((target / "app/old.py").exists())
        with self.assertRaisesRegex(SystemExit, "already exists"):
            self.run_tool("start", LAMP, target)

    def test_wrong_arguments_are_explained(self):
        for arguments, message in ((("start", "m11/none", "work"), "Unknown exercise"), (("start", "../m11", "work"), "Unknown exercise"),
                                   (("run", LAMP, "work"), "Usage|Start and check"), (("check", LAMP, self.root / "none"), "does not exist")):
            with self.subTest(arguments=arguments), self.assertRaisesRegex(SystemExit, message):
                self.run_tool(*arguments)

    def test_a_document_is_ready_without_open_parts(self):
        target = self.root / "plan"
        self.run_tool("start", PLAN, target)
        self.assertEqual(self.run_tool("check", PLAN, target), (1, "- plan.md: still has TODO\n%s: 1 problem(s).\n" % PLAN))
        self.write(target / "plan.md", "# Plan\n\nMine.\n")
        self.assertEqual(self.run_tool("check", PLAN, target)[0], 0)
        (target / "plan.md").unlink()
        self.assertIn("plan.md: missing", self.run_tool("check", PLAN, target)[1])

    def test_the_names_of_the_tests_that_failed(self):
        printed = "FAILED checks/test_a.py::test_one[x 1] - assert\nERROR checks/test_b.py - import\nFAILED checks/test_a.py::test_two\n"
        self.assertEqual([test or file for file, test in exercise.FAILED.findall(printed)], ["test_one", "checks/test_b.py", "test_two"])

    def test_the_cases_that_prove_an_exercise(self):
        self.assertEqual([(case[1], case[3], case[4]) for case in cases([LAMP], True)],
                         [("the answer passes", True, []), ("the start does not pass", False, ["test_on"]), ("defect: off", True, ["test_on"])])
        self.assertEqual(len(list(cases([LAMP], False))), 2)

    def test_a_wrong_shape_is_found(self):
        self.assertEqual(shape_errors(LAMP) + shape_errors(PLAN), [])
        defect = self.data["defects"][0]
        for expected, changes in (("unknown key extra", {"extra": 1}), ("startProblems is empty", {"startProblems": []}),
                                  ("must appear once", {"defects": [dict(defect, old="none")]}),
                                  ("which tests must fail", {"defects": [dict(defect, fails=[])]})):
            with self.subTest(expected=expected):
                self.save(**changes)
                self.assertIn(expected, "\n".join(shape_errors(LAMP)))
        self.save()
        self.write(self.practice / LAMP / "start/app/lamp.py", "ON = False\n")
        self.assertIn("on purpose", "\n".join(shape_errors(LAMP)))


if __name__ == "__main__":
    unittest.main()
