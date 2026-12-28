"""Check the pages of the projects: sections, code equal to the files of the answer, and links. Standard library only."""
import re

from scripts.assessments import LOCALES, answer_files, from_disk
from scripts.pages import FENCE, format_errors

SECTIONS = {
    "en": ("Context", "Requirements", "Start", "What the checker sees", "Rubric", "Extensions"),
    "pt-BR": ("Contexto", "Requisitos", "Início", "O que o verificador vê", "Rubrica", "Extensões"),
    "es": ("Contexto", "Requisitos", "Inicio", "Qué ve el verificador", "Rúbrica", "Extensiones"),
}
SOLUTION = {
    "en": ("Files", "Verification", "Decisions", "What was left out", "Extensions"),
    "pt-BR": ("Arquivos", "Verificação", "Decisões", "O que ficou de fora", "Extensões"),
    "es": ("Archivos", "Verificación", "Decisiones", "Lo que quedó fuera", "Extensiones"),
}


def headings(text):
    return tuple(re.findall(r"^## (.+)$", FENCE.sub("", text), re.MULTILINE))


def project_errors(slug, read=from_disk):
    """List the problems of one project in the three languages."""
    errors, name = [], "m09/" + slug
    codes = {}
    for locale, suffix in LOCALES.items():
        statement, solution = ("projects/%s/%sREADME%s.md" % (slug, folder, suffix) for folder in ("", "solution/"))
        for path, sections in ((statement, SECTIONS[locale]), (solution, SOLUTION[locale])):
            if headings(read(path)) != sections:
                errors.append("%s: expected the sections %s" % (path, ", ".join(sections)))
            errors += format_errors(path, read)
            codes.setdefault(path.replace(suffix + ".md", ".md"), []).append(FENCE.findall(read(path)))
        for command in ("start", "check"):
            if "python practice/exercise.py %s %s ../%s\n" % (command, name, slug) not in read(statement):
                errors.append("%s: does not show the command %s" % (statement, command))
        if "](solution/README%s.md)" % suffix not in read(statement) or "](../README%s.md)" % suffix not in read(solution):
            errors.append(statement + ": the statement and the solution need links to each other")
        if read(statement).count("\n| ") < 5:
            errors.append(statement + ": the rubric needs a table")
        blocks = FENCE.findall(read(solution))
        for file, language, text in answer_files(name, read):
            if "](../../../practice/%s/answer/%s)" % (name, file) not in read(solution):
                errors.append("%s: no link to %s" % (solution, file))
            if text and (language, text + "\n") not in blocks:
                errors.append("%s: %s is not equal to the file of the answer" % (solution, file))
    errors.extend(path + ": the code differs between languages" for path, found in codes.items() if found.count(found[0]) != 3)
    return errors
