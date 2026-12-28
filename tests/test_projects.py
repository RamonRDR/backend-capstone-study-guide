"""The eight projects: statement, solution, start and planted defects."""
import unittest

from practice.exercise import PRACTICE, read_exercise
from scripts.assessments import Disk, curriculum
from scripts.projects import project_errors


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.slugs = [name.split(".")[1] for name in curriculum() if name.startswith("m09.")]

    def test_every_project(self):
        self.assertEqual(sorted(path.name for path in (PRACTICE / "m09").iterdir()), sorted(self.slugs))
        for slug in self.slugs:
            with self.subTest(slug=slug):
                self.assertEqual(project_errors(slug), [])
                exercise = read_exercise("m09/" + slug)
                if "milestone" in exercise:
                    self.assertGreaterEqual(len(exercise["defects"]), 5)

    def test_a_changed_page_is_found(self):
        class Changed(Disk):
            def __call__(self, path):
                text = super().__call__(path)
                return text if path.startswith(("practice/", "stockhouse/")) else text.replace("## Rubric\n", "## Notes\n").replace("\n+", "\n+ ")
        errors = "\n".join(project_errors(self.slugs[0], Changed()))
        self.assertIn("expected the sections", errors)
        self.assertIn("is not equal to the file of the answer", errors)


if __name__ == "__main__":
    unittest.main()
