"""The reference: 12 categories, 100 entries, the same fields and the same code in three languages."""
import unittest

from scripts.assessments import from_disk
from scripts.pages import published, reference_errors
from scripts.validate_curriculum import MANIFEST, parse_json


class ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = published(parse_json(from_disk(MANIFEST)), "reference-category")

    def test_every_category(self):
        self.assertEqual(sum(category["targetEntries"] for category in self.entries), 100)
        self.assertEqual(reference_errors(self.entries, from_disk), [])

    def test_a_changed_page_is_found(self):
        path = self.entries[0]["localizedPaths"]["en"]
        for old, new, expected in (("**Caution:** ", "", "missing field Caution"),
                                   ("\n```\n", "\n# more\n```\n", "the entries differ"),
                                   ("](https://", "](https://example.com/", "no official page"),
                                   ("../../modules/", "../modules/", "no lesson"),
                                   ("\n## ", "\n### ", "wrong number of entries")):
            with self.subTest(expected=expected):
                def read(name):
                    text = from_disk(name)
                    return text.replace(old, new, 1) if name == path else text
                self.assertIn(old, from_disk(path))
                self.assertIn(expected, "\n".join(reference_errors(self.entries, read)))


if __name__ == "__main__":
    unittest.main()
