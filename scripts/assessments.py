"""Quizzes, challenges, questions and mock interviews: the data in assessments/ is the source of the pages.

    python -m scripts.assessments            check the data and compare the pages with it
    python -m scripts.assessments --write    write the pages again
    python -m scripts.assessments --run      also run the quizzes that have a "check"

Standard library only, except --run, which needs the packages of Stockhouse and a PostgreSQL. Nobody edits the pages of quizzes, challenges and interviews by hand.
"""
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from practice.exercise import MILESTONES, NAME, files_in
from scripts.validate import ROOT

LOCALES = {"en": "", "pt-BR": ".pt-BR", "es": ".es"}
LEVELS = ("junior", "mid-level", "senior")
FOLDERS = {"junior": "junior", "mid-level": "mid", "senior": "senior"}
DIFFICULTIES = ("foundational", "intermediate", "advanced")
COUNTS = {"quizzes": 12, "challenges": 4, "questions": 8, "mocks": 1}
MINUTES = {"junior": 30, "mid-level": 45, "senior": 60}
LANGUAGES = {"bash", "diff", "http", "json", "powershell", "python", "sql", "text", "yaml"}
BY_SUFFIX = {".py": "python", ".sql": "sql", ".json": "json", ".md": "markdown", ".yaml": "yaml", ".yml": "yaml"}
LONG = 90
KEYS = {"quizzes": {"id", "seniority", "difficulty", "lessons", "type", "prompt", "answer", "explanation"},
        "challenges": {"id", "seniority", "difficulty", "lessons", "minutes", "exercise", "title", "statement", "explanation"},
        "questions": {"id", "seniority", "difficulty", "lessons", "question", "answer", "rubric"},
        "mocks": {"id", "seniority", "difficulty", "lessons", "minutes", "context", "stages"}}
OPTIONAL = {"quizzes": {"language", "code", "options", "check"}}
STAGE = {"title", "minutes", "prompt", "answer", "rubric"}
LETTERS = "ABCD"
WORDS = {
    "en": {"guide": "Guide", "answers": "Answers", "back": "Back to the statements", "minutes": "minutes", "true": "True", "false": "False",
           "answer": "Answer", "lessons": "Lessons", "question": "Question", "rubric": "Rubric", "stage": "Stage", "context": "Context",
           "difficulty": "Difficulty", "solution": "Solution", "exercise": "Files that change", "check": "Check",
           "junior": "Junior", "mid-level": "Mid-level", "senior": "Senior",
           "foundational": "foundational", "intermediate": "intermediate", "advanced": "advanced",
           "quizzes": "Write your answers before you open the page of answers. Compare them exactly: a letter, true or false, or the text.",
           "challenges": "Each challenge starts in a new folder, with a complete Stockhouse that has the problem. Run the commands from the folder of the guide, with the environment and the two variables of your Stockhouse. Change the files, run the checker and only then open the solution. Your names and your text may be different. Passing the checker does not prove that the work is perfect.",
           "questions": "Answer aloud in two or three minutes, as in an interview. Then compare with the model answer and use its rubric. The model is one good answer, not the only one.",
           "mocks": "Use a clock and answer aloud. Do not open the answers before the end. Give one point for each line of the rubric that you covered."},
    "pt-BR": {"guide": "Guia", "answers": "Respostas", "back": "Voltar para os enunciados", "minutes": "minutos", "true": "Verdadeiro", "false": "Falso",
              "answer": "Resposta", "lessons": "Aulas", "question": "Questão", "rubric": "Rubrica", "stage": "Etapa", "context": "Contexto",
              "difficulty": "Dificuldade", "solution": "Solução", "exercise": "Arquivos que mudam", "check": "Verificação",
              "junior": "Junior", "mid-level": "Mid-level", "senior": "Senior",
              "foundational": "fundamental", "intermediate": "intermediária", "advanced": "avançada",
              "quizzes": "Escreva suas respostas antes de abrir a página de respostas. Compare de forma exata: uma letra, verdadeiro ou falso, ou o texto.",
              "challenges": "Cada desafio começa em uma pasta nova, com um Stockhouse completo que tem o problema. Execute os comandos na pasta do guia, com o ambiente e as duas variáveis do seu Stockhouse. Mude os arquivos, execute o verificador e só então abra a solução. Os seus nomes e o seu texto podem ser diferentes. Passar no verificador não prova que o trabalho é perfeito.",
              "questions": "Responda em voz alta em dois ou três minutos, como em uma entrevista. Depois compare com a resposta-modelo e use a rubrica dela. O modelo é uma boa resposta, não a única.",
              "mocks": "Use um relógio e responda em voz alta. Não abra as respostas antes do fim. Dê um ponto para cada linha da rubrica que você cobriu."},
    "es": {"guide": "Guía", "answers": "Respuestas", "back": "Volver a los enunciados", "minutes": "minutos", "true": "Verdadero", "false": "Falso",
           "answer": "Respuesta", "lessons": "Lecciones", "question": "Pregunta", "rubric": "Rúbrica", "stage": "Etapa", "context": "Contexto",
           "difficulty": "Dificultad", "solution": "Solución", "exercise": "Archivos que cambian", "check": "Comprobación",
           "junior": "Junior", "mid-level": "Mid-level", "senior": "Senior",
           "foundational": "básica", "intermediate": "intermedia", "advanced": "avanzada",
           "quizzes": "Escribe tus respuestas antes de abrir la página de respuestas. Compáralas de forma exacta: una letra, verdadero o falso, o el texto.",
           "challenges": "Cada desafío empieza en una carpeta nueva, con un Stockhouse completo que tiene el problema. Ejecuta los comandos en la carpeta de la guía, con el entorno y las dos variables de tu Stockhouse. Cambia los archivos, ejecuta el verificador y solo entonces abre la solución. Tus nombres y tu texto pueden ser diferentes. Pasar el verificador no demuestra que el trabajo es perfecto.",
           "questions": "Responde en voz alta en dos o tres minutos, como en una entrevista. Después compara con la respuesta modelo y usa su rúbrica. El modelo es una buena respuesta, no la única.",
           "mocks": "Usa un reloj y responde en voz alta. No abras las respuestas antes del final. Suma un punto por cada línea de la rúbrica que cubriste."},
}


class Disk:
    """The files of this repository. The consumer gives the files of a snapshot in the same way."""

    def __call__(self, path):
        return (ROOT / path).read_text(encoding="utf-8")

    def under(self, folder):
        return files_in(ROOT / folder)


from_disk = Disk()


def answer_files(name, read=from_disk):
    """Show the answer of an exercise: a difference for a file that already existed, and the text of a new file."""
    exercise, shown = json.loads(read("practice/%s/exercise.json" % name)), []
    started = read.under("practice/%s/start" % name)
    milestone = "stockhouse/%s/" % exercise.get("milestone", "none")
    kept = set(read.under(milestone[:-1])) - set(exercise.get("remove", []))
    for file in read.under("practice/%s/answer" % name):
        after = read("practice/%s/answer/%s" % (name, file))
        if file in started:
            before = read("practice/%s/start/%s" % (name, file))
        elif file in kept:
            before = read(milestone + file)
        else:
            short = after.count("\n") <= LONG and "```" not in after
            shown.append((file, BY_SUFFIX.get(Path(file).suffix, "text"), after.rstrip("\n") if short else None))
            continue
        lines = difflib.unified_diff(before.splitlines(), after.splitlines(), lineterm="", n=2)
        shown.append((file, "diff", "\n".join(line for number, line in enumerate(lines) if number > 1)))
    return shown


def read_all(folder=ROOT / "assessments"):
    return {kind: json.loads((folder / (kind + ".json")).read_text(encoding="utf-8")) for kind in COUNTS}


def curriculum():
    manifest = json.loads((ROOT / "curriculum/manifest.json").read_text(encoding="utf-8"))
    return {entry["id"]: entry for module in manifest["modules"] for entry in module["entries"]}


def texts(value):
    """Yield every text in the three languages inside a record."""
    if isinstance(value, dict) and "en" in value:
        yield value
    elif isinstance(value, (dict, list)):
        for item in value.values() if isinstance(value, dict) else value:
            yield from texts(item)


def text_errors(value):
    if set(value) != set(LOCALES) or not all(isinstance(text, str) and text.strip() == text and text for text in value.values()):
        return ["a text needs the three languages: %r" % value]
    codes = [sorted(re.findall(r"`[^`]+`", text)) for text in value.values()]
    return [] if codes[0] == codes[1] == codes[2] else ["different inline code: " + value["en"][:60]]


def quiz_errors(record):
    kind, answer, options = record["type"], record["answer"], record.get("options", [])
    errors = [] if ("code" in record) == ("language" in record) else ["code and language go together"]
    if kind == "choice":
        shown = [json.dumps(option, sort_keys=True) for option in options]
        if len(options) != 4 or len(set(shown)) != 4 or answer not in list(LETTERS):
            errors.append("a choice needs four different options and a letter")
    elif options or not (isinstance(answer, bool) if kind == "boolean" else kind == "text" and isinstance(answer, str) and answer):
        errors.append("the answer does not fit the type " + str(kind))
    return errors


def record_errors(kind, record, lessons, read):
    missing = KEYS[kind] - set(record)
    unknown = set(record) - KEYS[kind] - OPTIONAL.get(kind, set())
    if missing or unknown:
        return ["keys missing %s, unknown %s" % (sorted(missing), sorted(unknown))]
    errors = [error for value in texts(record) for error in text_errors(value)]
    if record["difficulty"] not in DIFFICULTIES:
        errors.append("unknown difficulty")
    if not record["lessons"] or any(lesson not in lessons for lesson in record["lessons"]):
        errors.append("each record needs lessons that are published")
    parts = record["stages"] if kind == "mocks" else [record]
    if any(part.get("language", "text") not in LANGUAGES for part in parts):
        errors.append("unknown language of the code")
    if kind == "quizzes":
        errors.extend(quiz_errors(record))
    if kind == "questions" and len(record["rubric"]) != 4:
        errors.append("a question needs a rubric of four lines")
    if kind == "challenges" and (not NAME.fullmatch(record["exercise"])
                                  or "exercise.json" not in read.under("practice/" + record["exercise"])):
        errors.append("unknown exercise: " + record["exercise"])
    if kind == "mocks":
        if any(not STAGE <= set(stage) <= STAGE | {"code", "language"} or len(stage["rubric"]) < 4 for stage in parts):
            errors.append("each stage needs %s, and four lines in the rubric" % sorted(STAGE))
        elif not 4 <= len(parts) <= 6 or sum(stage["minutes"] for stage in parts) != record["minutes"] != 0:
            errors.append("the minutes of four to six stages must add up")
        if record["minutes"] != MINUTES[record["seniority"]]:
            errors.append("wrong duration")
    return errors


def data_errors(data, entries, read=from_disk):
    lessons = {name for name, entry in entries.items() if entry["type"] == "lesson" and entry["status"] == "published"}
    errors, seen = [], set()
    for kind, count in COUNTS.items():
        found = [record.get("seniority") for record in data[kind]]
        if found != [level for level in LEVELS for _ in range(count)]:
            errors.append("%s: expected %d of each level, in order" % (kind, count))
            continue
        for record in data[kind]:
            name = str(record.get("id"))
            if name in seen or not re.fullmatch(r"(quiz|challenge|question|mock)-[a-z0-9]+(-[a-z0-9]+)*", name):
                errors.append(name + ": invalid or repeated id")
            seen.add(name)
            errors.extend(name + ": " + error for error in record_errors(kind, record, lessons, read))
    return errors


def fence(record):
    return ["```%s\n%s\n```" % (record["language"], record["code"])] if "code" in record else []


def bullets(values, locale):
    return "\n".join("- " + value[locale] for value in values)


class Page:
    """One page in one language, with links that are relative to its folder."""

    def __init__(self, folder, locale, entries, read):
        self.folder, self.locale, self.entries, self.read, self.words = folder, locale, entries, read, WORDS[locale]
        self.up = "../" * (folder.count("/") + 1)

    def file(self, folder):
        return self.up + folder + "/README" + LOCALES[self.locale] + ".md"

    def lessons(self, record):
        names = [self.entries[name] for name in record["lessons"]]
        links = ["[%s](%s%s)" % (entry["titles"][self.locale], self.up, entry["localizedPaths"][self.locale]) for entry in names]
        return "**%s:** %s" % (self.words["lessons"], ", ".join(links))

    def facts(self, record):
        minutes = " · %d %s" % (record["minutes"], self.words["minutes"]) if "minutes" in record else ""
        return "**%s:** %s%s" % (self.words["difficulty"], self.words[record["difficulty"]], minutes)

    def render(self, title, blocks, links):
        home = "README.md" if self.locale == "en" else "docs/localized/README%s.md" % LOCALES[self.locale]
        languages = " · ".join("[%s](README%s.md)" % pair for pair in zip(("English", "Português", "Español"), LOCALES.values()))
        navigation = " · ".join(["[%s](%s%s)" % (self.words["guide"], self.up, home)] + links)
        return "\n\n".join(["# " + title, languages] + blocks + ["---", navigation]) + "\n"


def quiz_answer(record, page):
    if record["type"] == "choice":
        return "%s. %s" % (record["answer"], record["options"][LETTERS.index(record["answer"])][page.locale])
    return page.words[str(record["answer"]).lower()] if record["type"] == "boolean" else "`%s`" % record["answer"]


def quiz_blocks(records, page):
    statements, answers = [page.words["quizzes"]], []
    for number, record in enumerate(records, 1):
        heading = "## %s %d" % (page.words["question"], number)
        statements += [heading, record["prompt"][page.locale]] + fence(record)
        if record["type"] == "choice":
            statements.append("\n".join("- **%s.** %s" % (letter, option[page.locale]) for letter, option in zip(LETTERS, record["options"])))
        elif record["type"] == "boolean":
            statements.append("- %s\n- %s" % (page.words["true"], page.words["false"]))
        answers += [heading, "**%s:** %s" % (page.words["answer"], quiz_answer(record, page)),
                    record["explanation"][page.locale], page.lessons(record)]
    return statements, answers


def challenge_blocks(records, page):
    statements, answers = [page.words["challenges"]], []
    for number, record in enumerate(records, 1):
        level = page.words[record["seniority"]]
        heading = "## %d. %s" % (number, record["title"][page.locale])
        name = record["exercise"]
        shown = answer_files(name, page.read)
        folder = "../" + name.split("/")[1]
        statements += [heading, "**%s** · %s" % (level, page.facts(record)), record["statement"][page.locale],
                       "```bash\npython practice/exercise.py start %s %s\n```" % (name, folder),
                       "**%s:** %s" % (page.words["exercise"], ", ".join("`%s`" % file for file, _, _ in shown)),
                       "```bash\npython practice/exercise.py check %s %s\n```" % (name, folder), page.lessons(record)]
        answers.append(heading)
        for file, language, text in shown:
            answers.append("[`%s`](%spractice/%s/answer/%s)" % (file, page.up, name, file))
            answers += ["```%s\n%s\n```" % (language, text)] if text else []
        answers.append(record["explanation"][page.locale])
    return statements, answers


def question_blocks(records, page):
    statements, answers = [page.words["questions"]], []
    for number, record in enumerate(records, 1):
        heading = "## %s %d" % (page.words["question"], number)
        statements += [heading, "**%s** · %s" % (page.words[record["seniority"]], page.facts(record)), record["question"][page.locale]]
        answers += [heading, "**%s**" % record["question"][page.locale], record["answer"][page.locale],
                    "**%s**" % page.words["rubric"], bullets(record["rubric"], page.locale), page.lessons(record)]
    return statements, answers


def mock_blocks(records, page):
    record, = records
    statements = [page.facts(record), page.words["mocks"], "## " + page.words["context"], record["context"][page.locale]]
    answers = []
    for number, stage in enumerate(record["stages"], 1):
        heading = "## %s %d: %s" % (page.words["stage"], number, stage["title"][page.locale])
        statements += [heading, "**%d %s**" % (stage["minutes"], page.words["minutes"]), stage["prompt"][page.locale]] + fence(stage)
        answers += [heading, stage["answer"][page.locale], "**%s**" % page.words["rubric"], bullets(stage["rubric"], page.locale)]
    return statements, answers + [page.lessons(record)]


def pages(data, entries, read=from_disk):
    """Return the text of every page by its path. The answers are always in another page."""
    chapters = [("m11.challenges", challenge_blocks, data["challenges"]), ("m11.technical-questions", question_blocks, data["questions"])]
    for level in LEVELS:
        chapters.append(("m11.quiz-" + FOLDERS[level], quiz_blocks, [r for r in data["quizzes"] if r["seniority"] == level]))
        chapters.append(("m11.mock-" + FOLDERS[level], mock_blocks, [r for r in data["mocks"] if r["seniority"] == level]))
    result = {}
    for name, blocks, records in chapters:
        for locale, path in entries[name]["localizedPaths"].items():
            folder, title, words = path.rsplit("/", 1)[0], entries[name]["titles"][locale], WORDS[locale]
            other = folder + "/answers"
            page, answers = Page(folder, locale, entries, read), Page(other, locale, entries, read)
            result[path] = page.render(title, blocks(records, page)[0], ["[%s](%s)" % (words["answers"], page.file(other))])
            result[path.replace(folder, other, 1)] = answers.render(
                title + ": " + words["answers"].lower(), blocks(records, answers)[1], ["[%s](%s)" % (words["back"], answers.file(folder))])
    return result


def page_errors(expected, read=from_disk):
    errors = []
    for path, text in expected.items():
        try:
            same = read(path) == text
        except (OSError, KeyError):
            same = False
        if not same:
            errors.append(path + ": differs from the data; run python -m scripts.assessments --write")
    return errors


def check_errors(record, url=None, number=0):
    """Prove the answer of a quiz by running its code in a copy of the last milestone.

    "run" is "python" or "sql". With "sql", or with "database": true, the code finds the tables and the sample data in a
    schema of its own. The check may have its own "code", for a quiz that shows no code or only a part of it.
    """
    check = record["check"]
    code = check.get("code", record.get("code", ""))
    schema = "quiz_%d" % number
    environment = dict(os.environ, STOCKHOUSE_ENVIRONMENT="practice", PYTHONPATH=".", PYTHONDONTWRITEBYTECODE="1")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        copy = shutil.copytree(MILESTONES / "1.0", Path(folder) / "copy", ignore=shutil.ignore_patterns("__pycache__"))

        def run(*arguments):
            return subprocess.run([sys.executable, *arguments], cwd=copy, env=environment, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", timeout=60)

        def prepare(*arguments):
            """A step around the quiz. When it fails, the log must say why."""
            done = run(*arguments)
            if done.returncode:
                raise RuntimeError("%s: %s failed with code %d:\n%s" % (record["id"], " ".join(arguments), done.returncode, done.stdout))

        database = check["run"] == "sql" or check.get("database")
        if database:
            environment["STOCKHOUSE_DATABASE_URL"] = url
            prepare("tools/sql.py", "DROP SCHEMA IF EXISTS %s CASCADE; CREATE SCHEMA %s" % (schema, schema))
            environment["STOCKHOUSE_DATABASE_URL"] = url + "?options=-csearch_path%3D" + schema
            prepare("-m", "alembic", "upgrade", "head")
            prepare("-m", "app.seed")
        result = run("tools/sql.py", code) if check["run"] == "sql" else run("-c", code)
        if database:
            environment["STOCKHOUSE_DATABASE_URL"] = url
            prepare("tools/sql.py", "DROP SCHEMA %s CASCADE" % schema)
    found = (result.stdout.splitlines(), result.returncode)
    wanted = (check["output"], check.get("exitCode", 0))
    return [] if found == wanted else ["%s: expected %r, got %r" % (record["id"], wanted, found)]


def main():
    data, entries = read_all(), curriculum()
    problems = data_errors(data, entries)
    if not problems:
        expected = pages(data, entries)
        if "--write" in sys.argv[1:]:
            for path, text in expected.items():
                (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
                (ROOT / path).write_text(text, encoding="utf-8", newline="\n")
        problems = page_errors(expected)
    proved = [record for record in data["quizzes"] if "check" in record] if "--run" in sys.argv[1:] else []
    url = os.environ.get("STOCKHOUSE_DATABASE_URL")
    problems.extend(error for number, record in enumerate(proved) for error in check_errors(record, url, number))
    for problem in problems:
        print(problem, file=sys.stderr)
    print("Assessments: %d records, %d quizzes proved, %d errors." % (sum(map(len, data.values())), len(proved), len(problems)))
    return bool(problems)


if __name__ == "__main__":
    raise SystemExit(main())
