"""Prove the exercises of practice/m09 and practice/m11: the answer passes, the start and each planted defect do not.

`shape_errors` needs only the standard library. `prove` needs the packages of Stockhouse and a PostgreSQL.
"""
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from practice.exercise import MILESTONES, build, check, exercises, files_in, folder_of, read_exercise

KEYS = {"milestone", "remove", "startProblems", "suite", "notice", "defects"}
MARK = "on purpose"


def shape_errors(name):
    """What can be checked without running anything."""
    exercise, source = read_exercise(name), folder_of(name)
    errors = ["unknown key " + key for key in sorted(set(exercise) - KEYS)]
    if not exercise.get("startProblems"):
        errors.append("startProblems is empty: the start must not pass")
    if not files_in(source / "answer"):
        errors.append("no answer")
    if "milestone" not in exercise:
        return errors + ["%s: no answer for this document" % file for file in
                         sorted(set(files_in(source / "start")) - set(files_in(source / "answer")))]
    if not files_in(source / "checks") and not exercise.get("notice"):
        errors.append("nothing checks the work")
    for file in files_in(source / "start"):
        if file.endswith((".py", ".sql")) and MARK not in "".join((source / "start" / file).read_text(encoding="utf-8").splitlines(True)[:3]):
            errors.append("start/%s: its first lines must say that it has defects or parts missing %s" % (file, MARK))
    for file in files_in(source / "answer"):
        if file.endswith((".py", ".sql")) and MARK in (source / "answer" / file).read_text(encoding="utf-8"):
            errors.append("answer/%s: the mark of the start is still there" % file)
    for defect in exercise.get("defects", []):
        path = next((path for path in (source / "answer" / defect["file"], source / "start" / defect["file"],
                                       MILESTONES / exercise["milestone"] / defect["file"]) if path.exists()), None)
        if path is None or path.read_text(encoding="utf-8").count(defect["old"]) != 1:
            errors.append(defect["name"] + ": the text to replace must appear once")
        if not defect.get("fails"):
            errors.append(defect["name"] + ": say which tests must fail")
    return errors


def cases(names, defects):
    """Each proof as (name, label, defect, use the answer, expected problems)."""
    for name in names:
        exercise = read_exercise(name)
        yield name, "the answer passes", None, True, []
        yield name, "the start does not pass", None, False, exercise["startProblems"]
        if defects:
            for defect in exercise.get("defects", []):
                yield name, "defect: " + defect["name"], defect, True, defect["fails"]


def prove(names=None, defects=True, workers=3):
    """Yield (label, found, expected, printed text) for each case. The caller decides what to do with a difference."""
    def one(numbered):
        number, (name, label, defect, answer, expected) = numbered
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
            project = Path(temporary) / "project"
            build(name, project, answer)
            found, printed = check(name, project, "exercise_%d" % number, defect)
        return "%s, %s" % (name, label), sorted(found), sorted(expected), printed

    with ThreadPoolExecutor(workers) as pool:
        yield from pool.map(one, enumerate(cases(names or exercises(), defects)))


def main(arguments):
    """Prove some exercises by hand: python -m scripts.practice_contract m11/some-challenge"""
    wrong = 0
    for name in arguments or exercises():
        for error in shape_errors(name):
            wrong += 1
            print("%s: %s" % (name, error))
    for label, found, expected, printed in prove(arguments):
        same = found == expected
        wrong += not same
        print(("ok  " if same else "WRONG  ") + label, flush=True)
        if not same:
            print("    expected %r\n    found    %r\n%s" % (expected, found, printed[-3000:]))
    return 1 if wrong else 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main(sys.argv[1:]))
