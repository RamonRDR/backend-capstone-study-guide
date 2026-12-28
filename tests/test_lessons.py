"""Checks across the published lessons that the curriculum contract does not make."""
import unittest

from scripts.assessments import from_disk
from scripts.pages import lesson_errors, published
from scripts.validate_curriculum import MANIFEST, parse_json


class LessonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lessons = published(parse_json(from_disk(MANIFEST)), "lesson")

    def test_every_lesson(self):
        self.assertEqual(len(self.lessons), 68)
        self.assertEqual(lesson_errors(self.lessons, from_disk), [])

    def test_a_changed_page_is_found(self):
        path = "modules/m00/running-the-first-milestone/README.es.md"
        for old, new, expected in (("\n```\n", "\n# more\n```\n", "the code differs"),
                                   ("\n```\n", "\n```\n\n~~~bash\nls\n~~~\n", "three backticks"),
                                   ("](../answers/", "](answers/", "its own answer")):
            with self.subTest(expected=expected):
                def read(name):
                    text = from_disk(name)
                    return text.replace(old, new, 1) if name == path else text
                self.assertIn(old, from_disk(path))
                self.assertIn(expected, "\n".join(lesson_errors(self.lessons, read)))


if __name__ == "__main__":
    unittest.main()
