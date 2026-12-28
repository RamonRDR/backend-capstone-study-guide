"""Start and check the projects of M09 and the challenges of M11.

    python practice/exercise.py start m11/some-challenge ../some-challenge
    python practice/exercise.py check m11/some-challenge ../some-challenge

Run it from the folder of the guide, with the environment of your Stockhouse active, because "check" uses its packages.
"start" makes a new folder: a complete Stockhouse with the files of the exercise. "check" never changes that folder. It
makes a copy, runs the fixed tests of the exercise there, in a schema of its own, and ends with 1 when something fails.
It needs STOCKHOUSE_DATABASE_URL and STOCKHOUSE_ENVIRONMENT=practice. Passing does not prove that the work is perfect.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PRACTICE = Path(__file__).resolve().parent
MILESTONES = PRACTICE.parent / "stockhouse"
NAME = re.compile(r"m(?:09|11)/[a-z0-9]+(?:-[a-z0-9]+)*")
IGNORED = shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", "secrets", ".env", "*.dump")
FAILED = re.compile(r"^(?:FAILED|ERROR) (\S+?\.py)(?:::([^\s\[]+))?", re.MULTILINE)
# A document is finished when nothing that the template asked for is left.
OPEN = "TODO"


def exercises():
    """Every exercise by its name, in order."""
    return sorted(path.parent.relative_to(PRACTICE).as_posix() for path in PRACTICE.glob("m*/*/exercise.json"))


def folder_of(name):
    if not NAME.fullmatch(name) or not (PRACTICE / name / "exercise.json").exists():
        raise SystemExit("Unknown exercise. Choose one of:\n" + "\n".join(exercises()))
    return PRACTICE / name


def read_exercise(name):
    return json.loads((folder_of(name) / "exercise.json").read_text(encoding="utf-8"))


def files_in(folder):
    """The files of start/ or answer/, with the path that they have in the project."""
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*")
                  if path.is_file() and "__pycache__" not in path.parts) if folder.exists() else []


def build(name, target, answer=False):
    """Create the project of the exercise: the milestone, the files of start/ and, when asked, the files of answer/."""
    exercise, source = read_exercise(name), folder_of(name)
    if "milestone" in exercise:
        shutil.copytree(MILESTONES / exercise["milestone"], target, ignore=IGNORED)
    for file in exercise.get("remove", []):
        (target / file).unlink()
    for folder in ("start", "answer") if answer else ("start",):
        if (source / folder).exists():
            shutil.copytree(source / folder, target, dirs_exist_ok=True, ignore=IGNORED)


def replace(path, old, new):
    """Plant a defect: the text to replace must appear once."""
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise ValueError("%s: the text to replace must appear once: %r" % (path.name, old))
    path.write_text(text.replace(old, new), encoding="utf-8")


def run_tests(copy, targets, schema):
    """Run pytest in the copy. Return the names of the tests that failed, and the printed text."""
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=short", "-rfE", "-p", "no:cacheprovider", *targets],
                          cwd=copy, env=dict(os.environ, STOCKHOUSE_TEST_SCHEMA=schema), stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    failed = sorted({test or file for file, test in FAILED.findall(done.stdout)})
    if done.returncode and not failed:  # pytest itself could not work, for example because the folder tests/ is empty
        failed = ["pytest ended with %d" % done.returncode]
    return failed, done.stdout


def document_problems(name, folder):
    problems = []
    for file in files_in(folder_of(name) / "start"):
        path = folder / file
        if not path.exists():
            problems.append(file + ": missing")
        elif OPEN in path.read_text(encoding="utf-8"):
            problems.append(file + ": still has " + OPEN)
    return problems


def check(name, folder, schema="stockhouse_exercise", defect=None):
    """Return what is wrong in the project of this folder, and the text that explains it."""
    exercise, source = read_exercise(name), folder_of(name)
    if "milestone" not in exercise:
        return document_problems(name, folder), ""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        copy = Path(temporary) / "project"
        shutil.copytree(folder, copy, ignore=IGNORED)
        if defect:
            replace(copy / defect["file"], defect["old"], defect["new"])
        printed, problems = "", []
        if (source / "checks").exists():
            shutil.rmtree(copy / "checks", ignore_errors=True)
            shutil.copytree(source / "checks", copy / "checks", ignore=IGNORED)
            # The fixtures come from the milestone, so that a change in tests/conftest.py never changes the fixed tests.
            shutil.copy(MILESTONES / exercise["milestone"] / "tests/conftest.py", copy / "checks/conftest.py")
            problems, printed = run_tests(copy, ["checks"], schema)
            shutil.rmtree(copy / "checks")
        if exercise.get("suite") and not problems and not defect:
            failed, printed = run_tests(copy, exercise["suite"], schema)
            problems = ["your own test: " + test for test in failed] or unnoticed(name, exercise, copy, schema)
        return problems, printed


def unnoticed(name, exercise, copy, schema):
    """The tests of the project must fail when a defect of "notice" is in the code."""
    problems = []
    with tempfile.TemporaryDirectory() as temporary:
        original = Path(temporary) / "project"
        build(name, original)
        for defect in exercise.get("notice", []):
            path = copy / defect["file"]
            saved = path.read_bytes()
            if "old" in defect:
                replace(path, defect["old"], defect["new"])
            else:  # the file as the exercise gave it, with its defect
                shutil.copy(original / defect["file"], path)
            if not run_tests(copy, exercise["suite"], schema)[0]:
                problems.append("your tests do not notice: " + defect["name"])
            path.write_bytes(saved)
    return problems


def main(arguments):
    if len(arguments) != 3 or arguments[0] not in ("start", "check"):
        raise SystemExit(__doc__)
    command, name, folder = arguments[0], arguments[1], Path(arguments[2]).resolve()
    folder_of(name)
    if command == "start":
        if folder.exists():
            raise SystemExit("%s already exists. Choose another folder, so that no work is lost." % folder)
        build(name, folder)
        print("Ready: %s" % folder)
        return 0
    if not folder.is_dir():
        raise SystemExit("%s does not exist. Create it with: python practice/exercise.py start %s %s" % (folder, name, arguments[2]))
    problems, printed = check(name, folder)
    if problems and printed:
        print(printed)
    for problem in problems:
        print("- " + problem)
    print("%s: %d problem(s)." % (name, len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
