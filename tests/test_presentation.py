"""The generated parts of the READMEs and the curriculum index stay equal to their source."""
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts import presentation


class PresentationTests(unittest.TestCase):
    def copy(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name) / "guide"
        shutil.copytree(presentation.ROOT, root, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
        return root

    def test_repository(self):
        self.assertEqual(presentation.errors_of(), [])

    def test_changes_by_hand_are_found_and_write_restores_them(self):
        root = self.copy()
        readme, index = root / "docs/localized/README.es.md", root / "docs/curriculum.md"
        original = readme.read_text(encoding="utf-8"), index.read_text(encoding="utf-8")
        readme.write_text(original[0].replace("Elige tu idioma", "Idioma").replace("<td>M05</td>", "<td>M5</td>"),
                          encoding="utf-8")
        index.write_text(original[1].replace("1. [", "2. [", 1), encoding="utf-8")
        self.assertEqual(presentation.errors_of(root), [
            "docs/curriculum.md: differs from the manifest",
            "docs/localized/README.es.md: the header differs from scripts/presentation.py",
            "docs/localized/README.es.md: the roadmap differs from the manifest"])
        presentation.write(root)
        self.assertEqual((readme.read_text(encoding="utf-8"), index.read_text(encoding="utf-8")), original)

    def test_a_broken_local_link_is_found(self):
        root = self.copy()
        readme = root / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8") + "\n[Other](missing.md)\n", encoding="utf-8")
        self.assertEqual(presentation.errors_of(root), ["README.md: invalid local link missing.md"])

    def test_the_release_notes_and_the_version_are_checked(self):
        root = self.copy()
        for name, old, new in (("docs/releases/v1.0.0.pt-BR.md", "| Quizzes | 36 |", "| Quizzes | 35 |"),
                               ("docs/localized/README.es.md", "Versión 1.0.0", "Versión 0.9.0")):
            path = root / name
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count(old), 1)
            path.write_text(text.replace(old, new), encoding="utf-8")
        self.assertEqual(presentation.errors_of(root), [
            "docs/releases/v1.0.0.pt-BR.md: the numbers differ from the manifest",
            "docs/localized/README.es.md: the version differs from scripts/presentation.py"])

    def test_languages_and_guides(self):
        for locale, name in presentation.READMES.items():
            with self.subTest(locale=locale):
                header = presentation.header(locale)
                self.assertEqual(header.count("language-badges/"), 3)
                for _, repository, _ in presentation.GUIDES:
                    self.assertEqual(header.count(f"/{repository}/blob/main/{name}"), 1)


if __name__ == "__main__":
    unittest.main()
