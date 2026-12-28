import os
import tempfile
import unittest
from pathlib import Path

from scripts.project_smoke import SOURCE, main, milestones, program


class MilestoneTests(unittest.TestCase):
    def test_the_repository_has_milestones(self):
        self.assertEqual(milestones(SOURCE)[0].name, "0.1")

    def test_version_order_and_other_folders(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("0.10", "0.9", "1.0", "requirements", "0.1-draft"):
                (root / name).mkdir()
            (root / "0.2").write_text("a file is not a milestone", encoding="utf-8")
            self.assertEqual([path.name for path in milestones(root)], ["0.9", "0.10", "1.0"])

    def test_no_milestone_is_an_error(self):
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(ValueError):
            milestones(Path(folder))


class DatabaseTests(unittest.TestCase):
    def test_pgbin_comes_first(self):
        found = Path(program("initdb", {"PGBIN": "chosen"}))
        self.assertEqual((found.parent.name, found.stem), ("chosen", "initdb"))
        self.assertEqual(found.suffix, ".exe" if os.name == "nt" else "")

    def test_the_kind_of_database_is_required(self):
        for arguments in ([], ["sqlite"], ["native", "compose"]):
            with self.subTest(arguments=arguments), self.assertRaises(SystemExit):
                main(arguments)


if __name__ == "__main__":
    unittest.main()
