"""Checks across the published lessons that the curriculum contract does not make."""
import re
import unittest

from scripts.validate import ROOT
from scripts.validate_curriculum import LOCALES, MANIFEST, parse_json

SUFFIX = {"en": "", "pt-BR": ".pt-BR", "es": ".es"}
FENCE = re.compile(r"^```([a-z]*)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
ANSWER = re.compile(r"\(\.\./answers/(README[^)#]*)#([^)]+)\)")


def slug(title):
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class LessonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        entries = [e for m in parse_json(read(MANIFEST))["modules"] for e in m["entries"]]
        cls.lessons = [e for e in entries if e["type"] == "lesson" and e["status"] == "published"]

    def answers(self, entry, locale):
        return "modules/%s/answers/README%s.md" % (entry["moduleId"].lower(), SUFFIX[locale])

    def test_code_is_the_same_in_every_language(self):
        self.assertTrue(self.lessons)
        for entry in self.lessons:
            for paths in (entry["localizedPaths"], {k: self.answers(entry, k) for k in LOCALES}):
                english = FENCE.findall(read(paths["en"]))
                for locale in LOCALES[1:]:
                    with self.subTest(path=paths[locale]):
                        self.assertEqual(FENCE.findall(read(paths[locale])), english)

    def test_each_lesson_links_its_own_answer(self):
        for entry in self.lessons:
            for locale in LOCALES:
                with self.subTest(path=entry["localizedPaths"][locale]):
                    title = entry["titles"][locale]
                    self.assertEqual(set(ANSWER.findall(read(entry["localizedPaths"][locale]))),
                                     {("README%s.md" % SUFFIX[locale], slug(title))})
                    self.assertIn("\n## %s\n" % title, read(self.answers(entry, locale)))


if __name__ == "__main__":
    unittest.main()
