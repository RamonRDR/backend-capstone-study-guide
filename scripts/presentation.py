"""The header and the roadmap table of the three READMEs, the full curriculum index
and the numbers of the release notes.

They have one source: this file, curriculum/manifest.json and assessments/*.json.
Uses only the standard library, offline.

    python -m scripts.presentation          check the READMEs, the indexes and the release notes
    python -m scripts.presentation --write  write the generated parts again
"""
import json
import posixpath
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

from scripts.validate import ROOT, safe_target

READMES = {"en": "README.md", "pt-BR": "docs/localized/README.pt-BR.md",
           "es": "docs/localized/README.es.md"}
SUFFIX = {"en": "", "pt-BR": ".pt-BR", "es": ".es"}
INDEXES = {locale: f"docs/curriculum{suffix}.md" for locale, suffix in SUFFIX.items()}
LANGUAGES = (("English", "English (EN)"), ("Português", "Português do Brasil (PT-BR)"),
             ("Español", "Español (ES)"))
GITHUB = "https://github.com/RamonRDR"
GUIDES = (("study-python", "python-study-guide", "Python"), ("study-git", "git-study-guide", "Git"),
          ("study-sql", "sql-study-guide", "SQL"),
          ("study-terminal", "terminal-cli-study-guide", "Terminal"),
          ("study-http-api", "http-api-study-guide", "HTTP & API"),
          ("study-fastapi", "fastapi-study-guide", "FastAPI"),
          ("study-software-testing", "software-testing-study-guide", "Software Testing"))
CREATOR = (("LinkedIn", "https://www.linkedin.com/in/ramon-e-rodriguez/", "0A66C2"),
           ("Portfolio", "https://ramonrodriguez.com.br/", "334155"),
           ("RDR Labs", "https://rdrlabs.com.br/", "0F766E"), ("GitHub", GITHUB, "24292F"))
REPO = GITHUB + "/backend-capstone-study-guide"
VERSION = "1.0.0"
NOTES = {locale: f"docs/releases/v{VERSION}{suffix}.md" for locale, suffix in SUFFIX.items()}
PACKAGES = "stockhouse/1.0/requirements/runtime.in"
ACTIONS = REPO + "/actions/workflows/quality.yml"
# Evidence of the static counts: a successful run on main, read from its job logs.
RUN = "52290191047"
RUN_URL = f"{REPO}/actions/runs/{RUN}"
MAIN, TREE = "e059ba4", "bcbf983b"
DAY = ("2026", "12", "28")
REPOSITORY_TESTS, SERVICE_TESTS, EXERCISE_PROOFS, PROVED_QUIZZES = 83, 204, 142, 15
BADGE_SIZE = 'width="207" height="34"'
ACCENT, GREEN, BLUE, GRAY = "3F6B0A", "2E7D32", "176B87", "334155"
LABELS = {
    "en": {
        "slogan": "Study. Understand. Practice.",
        "banner": "Ramon Rodriguez Learning Hub, Backend Capstone Study Guide. Olive green stone arch with its top stone in place inside cyan "
                  "code braces and hexagon, with an open book. Study. Understand. Practice.",
        "choose": "Choose your language", "available": "Available in 3 languages",
        "explore": "Explore Learning Hub", "study": "Study", "current": "Current guide",
        "related": "What the other guides already teach",
        "creator": "Created and maintained by Ramon Rodriguez",
        "groups": ("Technology &amp; Continuous Integration", "Tools &amp; Dependencies",
                   "Testing &amp; Execution", "Documentation &amp; Repository Integrity",
                   "Engineering &amp; Development"),
        "snapshot": "Verified snapshot: {run}, main {main}, tree {tree}, {year}-{month}-{day} UTC. "
                    "The numbers are from that run on Ubuntu, not live. On Windows, the "
                    "planted defects of the exercises do not run. The groups are different: do not add them.",
        "table": ("ID", "Module", "First entry", "Entries"),
        "totals": ("Modules", "Entries", "Projects", "Quizzes", "Challenges",
                   "Interview questions", "Mock interviews"),
        "index": ("Full curriculum",
                  "All the entries, in the order of study. The [README](%s) shows how to start."),
        "answers": "Answers of the module",
        "version": "Version {} · [Release notes]({})",
        "inventory": ("Inventory", "Count", "Modules", "Published entries", "Lessons", "Practical projects",
                      "Reference categories", "Reference entries", "Quizzes", "Challenges",
                      "Technical interview questions", "Mock interviews"),
    },
    "pt-BR": {
        "slogan": "Estude. Entenda. Pratique.",
        "banner": "Ramon Rodriguez Learning Hub, Backend Capstone Study Guide. Arco de pedras verde-oliva com a pedra do topo no lugar dentro "
                  "de chaves de código e hexágono ciano, com um livro aberto. Estude. Entenda. Pratique.",
        "choose": "Escolha seu idioma", "available": "Disponível em 3 idiomas",
        "explore": "Explore o Learning Hub", "study": "Estude", "current": "Guia atual",
        "related": "O que os outros guias já ensinam",
        "creator": "Criado e mantido por Ramon Rodriguez",
        "groups": ("Tecnologia e integração contínua", "Ferramentas e dependências",
                   "Testes e execução", "Documentação e integridade do repositório",
                   "Engenharia e desenvolvimento"),
        "snapshot": "Registro verificado: {run}, main {main}, árvore {tree}, {day}/{month}/{year} UTC. "
                    "Os números são dessa execução no Ubuntu, não ao vivo. No Windows, os "
                    "defeitos plantados dos exercícios não rodam. Os grupos são diferentes: não some os números.",
        "table": ("ID", "Módulo", "Primeira entrada", "Entradas"),
        "totals": ("Módulos", "Entradas", "Projetos", "Quizzes", "Desafios",
                   "Perguntas técnicas", "Simulados"),
        "index": ("Currículo completo",
                  "Todas as entradas, na ordem de estudo. O [README](%s) mostra como começar."),
        "answers": "Respostas do módulo",
        "version": "Versão {} · [Notas da versão]({})",
        "inventory": ("Inventário", "Quantidade", "Módulos", "Entradas publicadas", "Aulas",
                      "Projetos práticos", "Categorias de referência", "Registros de referência",
                      "Quizzes", "Desafios", "Perguntas técnicas", "Simulados"),
    },
    "es": {
        "slogan": "Estudia. Comprende. Practica.",
        "banner": "Ramon Rodriguez Learning Hub, Backend Capstone Study Guide. Arco de piedras verde oliva con la piedra superior en su lugar dentro de "
                  "llaves de código y hexágono cian, con un libro abierto. Estudia. Comprende. Practica.",
        "choose": "Elige tu idioma", "available": "Disponible en 3 idiomas",
        "explore": "Explora Learning Hub", "study": "Estudia", "current": "Guía actual",
        "related": "Lo que ya enseñan las otras guías",
        "creator": "Creado y mantenido por Ramon Rodriguez",
        "groups": ("Tecnología e integración continua", "Herramientas y dependencias",
                   "Pruebas y ejecución", "Documentación e integridad del repositorio",
                   "Ingeniería y desarrollo"),
        "snapshot": "Registro verificado: {run}, main {main}, árbol {tree}, {day}/{month}/{year} UTC. "
                    "Los números son de esa ejecución en Ubuntu, no en vivo. En Windows, los "
                    "defectos plantados de los ejercicios no se ejecutan. Los grupos son diferentes: no sumes los números.",
        "table": ("ID", "Módulo", "Primera entrada", "Entradas"),
        "totals": ("Módulos", "Entradas", "Proyectos", "Quizzes", "Desafíos",
                   "Preguntas técnicas", "Simulacros"),
        "index": ("Currículo completo",
                  "Todas las entradas, en el orden de estudio. El [README](%s) muestra cómo empezar."),
        "answers": "Respuestas del módulo",
        "version": "Versión {} · [Notas de la versión]({})",
        "inventory": ("Inventario", "Cantidad", "Módulos", "Entradas publicadas", "Lecciones",
                      "Proyectos prácticos", "Categorías de referencia", "Registros de referencia",
                      "Quizzes", "Desafíos", "Preguntas técnicas", "Simulacros"),
    },
}
TARGET = re.compile(r"\]\(([^)\s]+)\)|(?:href|src)=\"([^\"]+)\"")
TABLE = re.compile(r'<table align="center">.*?</table>\n\n[^\n]*', re.S)


def load(root, path):
    return json.loads((Path(root) / path).read_text(encoding="utf-8"))


def version(package):
    """The fixed version of a package of Stockhouse, from its list of requirements."""
    source = (ROOT / PACKAGES).read_text(encoding="utf-8")
    return re.search(rf"^{package}==([0-9.]+)$", source, re.MULTILINE)[1]


def relative(locale, path):
    return posixpath.relpath(path, posixpath.dirname(READMES[locale]) or ".")


def link(href, inner, title=""):
    return f'<a href="{href}"{f" title={chr(34)}{escape(title)}{chr(34)}" if title else ""}>{inner}</a>'


def image(src, alt):
    return f'<img src="{src}" alt="{escape(alt)}" {BADGE_SIZE} />'


def shield(label, value, color, href):
    """A static badge. The hyphens inside a label are written twice for shields.io."""
    parts = [quote(part.replace("-", "--"), safe="") for part in (label, value) if part]
    alt = escape(" ".join(part for part in (label, value) if part))
    return link(href, f'<img alt="{alt}" src="https://img.shields.io/badge/{"-".join([*parts, color])}" />')


def paragraph(*lines):
    return ('<p align="center">', *("  " + line for line in lines), "</p>")


def header(locale):
    text, suffix, code = LABELS[locale], SUFFIX[locale], locale.lower()

    def here(path):
        return relative(locale, path)

    def asset(name):
        return here("docs/assets/learning-hub/" + name)

    foundation = "docs/specs/project-foundation/"
    packages = here(PACKAGES)
    groups = (
        (shield("Python", "3.12", "3776AB", here(".github/workflows/quality.yml")),
         shield("CI runners", "Ubuntu · Windows", GRAY, here(f"docs/adr/0010-platform-compatibility{suffix}.md")),
         shield("License", "MIT", GREEN, here("LICENSE")),
         link(ACTIONS, f'<img alt="GitHub Actions Quality" src="{ACTIONS}/badge.svg?branch=main" />')),
        (shield("FastAPI", version("fastapi"), BLUE, packages),
         shield("SQLAlchemy", version("sqlalchemy"), BLUE, packages),
         shield("Alembic", version("alembic"), BLUE, packages),
         shield("PostgreSQL", "17", BLUE, here("stockhouse/1.0/compose.yaml")),
         shield("Actions", "full commit SHA", BLUE, here(f"docs/adr/0003-dependency-policy{suffix}.md"))),
        (shield("Repository tests", f"{REPOSITORY_TESTS} PASS", GREEN, RUN_URL),
         shield("Stockhouse 1.0 tests", f"{SERVICE_TESTS} PASS", GREEN, RUN_URL),
         shield("Exercise proofs", f"{EXERCISE_PROOFS} PASS", GREEN, RUN_URL),
         shield("Proved quizzes", f"{PROVED_QUIZZES} PASS", GREEN, RUN_URL)),
        (shield("Documentation", "EN · PT-BR · ES", BLUE, here(INDEXES[locale])),
         shield("Curriculum", "PASS", GREEN, RUN_URL),
         shield("Integration contract", "schema 1", BLUE, here(f"docs/learning-hub/handoff{suffix}.md"))),
        (shield("Practical projects", "8", ACCENT, here(f"projects/supplier-registry/README{suffix}.md")),
         shield("Reference entries", "100", ACCENT, here(f"reference/README{suffix}.md")),
         shield("SDD", "Specifications", ACCENT, here(f"{foundation}specification{suffix}.md"))),
    )
    technical = []
    for title, badges in zip(text["groups"], groups):
        technical += ["", "<hr />", ""] if technical else []
        technical += [f'<p align="center"><strong>{title}</strong></p>', *paragraph(*badges)]
    snapshot = text["snapshot"].format(run=link(RUN_URL, f"GitHub Actions run {RUN}"), main=MAIN, tree=TREE,
                                       year=DAY[0], month=DAY[1], day=DAY[2])
    return "\n".join((
        "# Backend Capstone Study Guide", "",
        " · ".join(f"[{name}]({here(path)})" for (name, _), path in zip(LANGUAGES, READMES.values())), "",
        '<div align="center">', "", f"### {text['slogan']}", "",
        f'<img src="{asset("banner.png")}" alt="{escape(text["banner"])}" width="100%" />', "",
        f'<p align="center"><strong>{text["choose"]}</strong><br/><sub>{text["available"]}</sub></p>',
        *paragraph(*(link(here(path), image(here(f"docs/assets/language-badges/language-{key.lower()}-v2.svg"), alt))
                     for (_, alt), (key, path) in zip(LANGUAGES, READMES.items()))), "",
        "<!-- learning-hub:start -->",
        f'<p align="center"><strong>Ramon Rodriguez Learning Hub</strong><br/><sub>{text["slogan"]}</sub></p>',
        '<p align="center">' + link(f"{GITHUB}/learning-hub/blob/main/{READMES[locale]}",
                                    image(asset(f"badge-{code}.svg"), text["explore"])) + "</p>",
        *paragraph(*(link(f"{GITHUB}/{repository}/blob/main/{READMES[locale]}",
                          image(asset(f"{prefix}-{code}.svg"), f"{text['study']} {name}"))
                     for prefix, repository, name in GUIDES),
                   link(here(READMES[locale]), image(
                       asset(f"study-backend-capstone-{code}.svg"),
                       f"{text['study']} Backend Capstone ({text['current']})"), text["current"]),
                   f"<br/><sub>{text['current']}: Backend Capstone</sub>"),
        '<p align="center">' + link(here(f"{foundation}overlap-map{suffix}.md"), text["related"]) + "</p>",
        "<!-- learning-hub:end -->", "",
        f'<p align="center"><sub>{text["creator"]}</sub></p>',
        *paragraph(*(shield(name, "", color, url) for name, url, color in CREATOR)), "",
        "<hr />", "", "<!-- technical-badges:start -->", *technical, "",
        f"<sub>{snapshot}</sub>", "<!-- technical-badges:end -->", "", "</div>"))


def roadmap(root, locale):
    """The centered table of the modules and the line with the totals."""
    text, modules = LABELS[locale], load(root, "curriculum/manifest.json")["modules"]
    rows = []
    for module in modules:
        first = module["entries"][0]
        start = link(relative(locale, first["localizedPaths"][locale]), escape(first["titles"][locale]))
        rows.append(f'  <tr><td>{module["id"]}</td><td>{escape(module["titles"][locale])}</td>'
                    f'<td>{start}</td><td align="right">{len(module["entries"])}</td></tr>')
    entries = [entry for module in modules for entry in module["entries"]]
    totals = (len(modules), len(entries), sum(entry["type"] == "project" for entry in entries),
              *(len(load(root, f"assessments/{name}.json"))
                for name in ("quizzes", "challenges", "questions", "mocks")))
    head = "".join(f'<th scope="col">{column}</th>' for column in text["table"])
    return "\n".join((
        '<table align="center">', f"<thead><tr>{head}</tr></thead>", "<tbody>", *rows, "</tbody>",
        "</table>", "", " · ".join(f"{label}: {total}" for label, total in zip(text["totals"], totals))))


def index(root, locale):
    """The page with every entry, in the order of study, and the answers of each module."""
    text, folder = LABELS[locale], posixpath.dirname(INDEXES[locale])
    title, intro = text["index"]
    parts = [f"# {title}",
             " · ".join(f"[{name}]({posixpath.basename(path)})"
                        for (name, _), path in zip(LANGUAGES, INDEXES.values())),
             intro % posixpath.relpath(READMES[locale], folder)]
    for module in load(root, "curriculum/manifest.json")["modules"]:
        parts.append(f"## {module['id']} · {module['titles'][locale]}")
        parts.append("\n".join(
            f"{number}. [{entry['titles'][locale]}]({posixpath.relpath(entry['localizedPaths'][locale], folder)})"
            for number, entry in enumerate(module["entries"], 1)))
        if module["entries"][0]["type"] == "lesson":
            answers = f"../modules/{module['id'].lower()}/answers/README{SUFFIX[locale]}.md"
            parts.append(f"[{text['answers']}]({answers})")
    return "\n\n".join(parts) + "\n"


def inventory(root, locale):
    """The table of the release notes, counted from the manifest and the assessments."""
    manifest = load(root, "curriculum/manifest.json")
    kinds = [entry["type"] for module in manifest["modules"] for entry in module["entries"]]
    counts = (len(manifest["modules"]), len(kinds),
              *(kinds.count(kind) for kind in ("lesson", "project", "reference-category")),
              manifest["inventory"]["referenceEntries"],
              *(len(load(root, f"assessments/{name}.json"))
                for name in ("quizzes", "challenges", "questions", "mocks")))
    title, count, *labels = LABELS[locale]["inventory"]
    return "\n".join((f"| {title} | {count} |", "| --- | ---: |",
                      *(f"| {label} | {number} |" for label, number in zip(labels, counts))))


def errors_of(root=ROOT):
    root, errors = Path(root), []
    for locale, name in READMES.items():
        text = (root / name).read_text(encoding="utf-8")
        if not text.startswith(header(locale) + "\n\n"):
            errors.append(f"{name}: the header differs from scripts/presentation.py")
        if text.count(roadmap(root, locale)) != 1:
            errors.append(f"{name}: the roadmap differs from the manifest")
        for markdown, attribute in TARGET.findall(text):
            target = markdown or attribute
            if not target.startswith("https://") and not safe_target(root, root / name, target):
                errors.append(f"{name}: invalid local link {target}")
        page = root / INDEXES[locale]
        if not page.is_file() or page.read_text(encoding="utf-8") != index(root, locale):
            errors.append(f"{INDEXES[locale]}: differs from the manifest")
        if text.count(LABELS[locale]["version"].format(VERSION, relative(locale, NOTES[locale]))) != 1:
            errors.append(f"{name}: the version differs from scripts/presentation.py")
        if (root / NOTES[locale]).read_text(encoding="utf-8").count(inventory(root, locale)) != 1:
            errors.append(f"{NOTES[locale]}: the numbers differ from the manifest")
    return errors


def write(root=ROOT):
    """Write the generated parts. The text between them stays as it is."""
    for locale, name in READMES.items():
        path = Path(root) / name
        body = path.read_text(encoding="utf-8").split("\n\n</div>\n\n", 1)[1]
        body, count = TABLE.subn(lambda match: roadmap(root, locale), body)
        if count != 1:
            raise ValueError(f"{name}: expected one roadmap table")
        path.write_text(header(locale) + "\n\n" + body, encoding="utf-8", newline="\n")
        (Path(root) / INDEXES[locale]).write_text(index(root, locale), encoding="utf-8", newline="\n")


def main(arguments=()):
    if list(arguments) == ["--write"]:
        write()
    elif arguments:
        print("usage: python -m scripts.presentation [--write]", file=sys.stderr)
        return 2
    errors = errors_of()
    for error in errors:
        print(error, file=sys.stderr)
    print(f"Presentation: {len(READMES)} README files and {len(INDEXES)} indexes, "
          f"{len(NOTES)} release notes; {len(errors)} errors.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
