"""The reference: 12 categories, 100 entries, the same fields and the same code in three languages."""
import re
import unittest

from scripts.validate import ROOT
from scripts.validate_curriculum import LOCALES, MANIFEST, parse_json

FIELDS = {"en": ("Syntax", "Example", "Caution", "Learn"), "pt-BR": ("Sintaxe", "Exemplo", "Cuidado", "Aprenda"),
          "es": ("Sintaxis", "Ejemplo", "Cuidado", "Aprende")}
SUFFIX = {"en": "", "pt-BR": ".pt-BR", "es": ".es"}
CODE = re.compile(r"^```([a-z]+)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
OFFICIAL = ("https://www.postgresql.org/docs/17/", "https://docs.sqlalchemy.org/en/21/", "https://alembic.sqlalchemy.org/en/latest/",
            "https://fastapi.tiangolo.com/", "https://docs.pytest.org/en/stable/", "https://docs.python.org/3/",
            "https://docs.docker.com/", "https://docs.github.com/en/", "https://git-scm.com/docs/",
            "https://www.rfc-editor.org/rfc/", "https://cheatsheetseries.owasp.org/cheatsheets/",
            "https://semver.org/", "https://keepachangelog.com/en/", "https://adr.github.io/", "https://www.psycopg.org/psycopg3/docs/",
            "https://pip.pypa.io/en/stable/", "https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/")


def from_disk(path):
    return (ROOT / path).read_text(encoding="utf-8")


def parts(text):
    """The entries of one category page: heading and body, with the code taken out of the way."""
    codes = CODE.findall(text)
    pieces = CODE.sub("CODE", text).partition("\n---\n")[0].split("\n## ")[1:]
    return codes, [piece.partition("\n") for piece in pieces]


def reference_errors(entries, read):
    errors, headings = [], []
    for category in entries:
        pages = {locale: parts(read(category["localizedPaths"][locale])) for locale in LOCALES}
        for locale, (codes, found) in pages.items():
            name, suffix = category["id"] + " " + locale, SUFFIX[locale]
            if len(found) != category["targetEntries"]:
                errors.append("%s: wrong number of entries: %d" % (name, len(found)))
            if codes != pages["en"][0] or [head for head, _, _ in found] != [head for head, _, _ in pages["en"][1]]:
                errors.append(name + ": the entries differ from the English ones")
            for head, _, body in found:
                where = "%s: %s" % (name, head)
                if body.count("CODE") != 2:
                    errors.append(where + ": expected a syntax and an example")
                errors += [where + ": missing field " + field for field in FIELDS[locale] if "**%s" % field not in body]
                if not re.search(r"\]\(\.\./\.\./modules/m\d\d/[a-z0-9-]+/README%s\.md\)" % re.escape(suffix), body):
                    errors.append(where + ": no lesson in the same language")
                if not any("](" + address in body for address in OFFICIAL):
                    errors.append(where + ": no official page")
        headings += [head for head, _, _ in pages["en"][1]]
    errors += ["repeated entry: " + head for head in sorted(set(headings)) if headings.count(head) > 1]
    return errors


class ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = [e for m in parse_json(from_disk(MANIFEST))["modules"] for e in m["entries"]
                       if e["type"] == "reference-category" and e["status"] == "published"]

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
