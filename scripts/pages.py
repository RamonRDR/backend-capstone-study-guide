"""Checks of the published lessons and of the reference in the three languages. Standard library only.

"read" returns the text of a path: from the disk in the tests, or from a snapshot in the consumer.
"""
import re

from scripts.validate_curriculum import LOCALES

FIELDS = {"en": ("Syntax", "Example", "Caution", "Learn"), "pt-BR": ("Sintaxe", "Exemplo", "Cuidado", "Aprenda"),
          "es": ("Sintaxis", "Ejemplo", "Cuidado", "Aprende")}
SUFFIX = {"en": "", "pt-BR": ".pt-BR", "es": ".es"}
FENCE = re.compile(r"^```(\w*)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
# Other ways to write code in Markdown: other fences, indented lines and HTML.
OTHER_CODE = re.compile(r"```|~~~|^(?: {4}| {0,3}\t)|^\s*<|<(?:pre|code)\b", re.MULTILINE | re.IGNORECASE)
ANSWER = re.compile(r"\(\.\./answers/(README[^)#]*)#([^)]+)\)")
CODE = re.compile(r"^```([a-z]+)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
OFFICIAL = ("https://www.postgresql.org/docs/17/", "https://docs.sqlalchemy.org/en/21/", "https://alembic.sqlalchemy.org/en/latest/",
            "https://fastapi.tiangolo.com/", "https://docs.pytest.org/en/stable/", "https://docs.python.org/3/",
            "https://docs.docker.com/", "https://docs.github.com/en/", "https://git-scm.com/docs/",
            "https://www.rfc-editor.org/rfc/", "https://cheatsheetseries.owasp.org/cheatsheets/",
            "https://semver.org/", "https://keepachangelog.com/en/", "https://adr.github.io/", "https://www.psycopg.org/psycopg3/docs/",
            "https://pip.pypa.io/en/stable/", "https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/")


def format_errors(path, read):
    """Accept one format of code block, so the comparison between languages sees all the code."""
    if OTHER_CODE.search(FENCE.sub("", read(path))):
        return [path + ": code blocks need three backticks at the start of the line"]
    return []


def published(manifest, kind):
    return [entry for module in manifest["modules"] for entry in module["entries"]
            if entry["type"] == kind and entry["status"] == "published"]


def slug(title):
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def answers_path(entry, locale):
    return "modules/%s/answers/README%s.md" % (entry["moduleId"].lower(), SUFFIX[locale])


def lesson_errors(entries, read):
    """Require the same code in every language, and in each lesson a link to its own answer."""
    errors = []
    for entry in entries:
        for paths in (entry["localizedPaths"], {locale: answers_path(entry, locale) for locale in LOCALES}):
            errors += [error for path in paths.values() for error in format_errors(path, read)]
            english = FENCE.findall(read(paths["en"]))
            errors += [paths[locale] + ": the code differs from the English page" for locale in LOCALES[1:]
                       if FENCE.findall(read(paths[locale])) != english]
        for locale in LOCALES:
            path, title = entry["localizedPaths"][locale], entry["titles"][locale]
            if (set(ANSWER.findall(read(path))) != {("README%s.md" % SUFFIX[locale], slug(title))}
                    or "\n## %s\n" % title not in read(answers_path(entry, locale))):
                errors.append(path + ": a link to its own answer is required")
    return errors


def parts(text):
    """The entries of one category page: heading and body, with the code taken out of the way."""
    codes = CODE.findall(text)
    pieces = CODE.sub("CODE", text).partition("\n---\n")[0].split("\n## ")[1:]
    return codes, [piece.partition("\n") for piece in pieces]


def reference_errors(entries, read):
    """Require the planned number of entries, each one complete, unique and equal in every language."""
    errors, headings = [], []
    for category in entries:
        pages = {locale: parts(read(category["localizedPaths"][locale])) for locale in LOCALES}
        for locale, (codes, found) in pages.items():
            errors += format_errors(category["localizedPaths"][locale], read)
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
