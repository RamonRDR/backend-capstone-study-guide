"""Judge the tests: plant one defect at a time in a copy of the project, and see whether the suite notices.

    python tools/judge.py              every defect of tools/defects.json
    python tools/judge.py "a lock"     only the defects with this text in the name

It never changes your files. Each copy runs in a schema of its own, in the database of STOCKHOUSE_DATABASE_URL.
It ends with 1 when a defect was missed.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ("app", "migrations", "queries", "tests", "tools", "CHANGELOG.md", "alembic.ini", "contract.json", "pytest.ini")


def copy_with(defect: dict | None, folder: Path) -> None:
    for name in PARTS:
        source = ROOT / name
        if source.is_dir():
            shutil.copytree(source, folder / name, ignore=shutil.ignore_patterns("__pycache__"))
        elif source.exists():
            shutil.copy(source, folder / name)
    if defect:
        path = folder / defect["file"]
        text = path.read_text(encoding="utf-8")
        if text.count(defect["old"]) != 1:
            raise SystemExit(f"{defect['name']}: the text to replace must appear once in {defect['file']}")
        path.write_text(text.replace(defect["old"], defect["new"]), encoding="utf-8")


def run_suite(defect: dict | None, number: int) -> tuple[int, str]:
    """Return the exit code of pytest and the first test that failed."""
    with tempfile.TemporaryDirectory() as folder:
        copy_with(defect, Path(folder))
        done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "--tb=no", "-p", "no:cacheprovider"], cwd=folder,
                              env=dict(os.environ, STOCKHOUSE_TEST_SCHEMA=f"stockhouse_judge_{number}"),
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    first = next((line for line in done.stdout.splitlines() if line.startswith(("FAILED", "ERROR"))), done.stdout[-500:])
    return done.returncode, first.split(" - ")[0]


def main() -> int:
    wanted = sys.argv[1] if len(sys.argv) > 1 else ""
    defects = json.loads((ROOT / "tools/defects.json").read_text(encoding="utf-8"))
    defects = [defect for defect in defects if wanted in defect["name"]]
    code, first = run_suite(None, 0)
    if code:
        raise SystemExit(f"The suite must pass before it can be judged.\n{first}")
    missed = 0
    with ThreadPoolExecutor(3) as pool:
        for defect, (code, first) in zip(defects, pool.map(run_suite, defects, range(1, len(defects) + 1))):
            # 1 means that tests failed. Any other code means that pytest itself could not work.
            if code not in (0, 1):
                raise SystemExit(f"{defect['name']}: pytest ended with {code}\n{first}")
            missed += code == 0
            print(f"{'caught' if code else 'MISSED'}  {defect['name']}" + (f"\n        {first}" if code else ""), flush=True)
    print(f"{len(defects) - missed} of {len(defects)} defects caught.")
    return bool(missed)


if __name__ == "__main__":
    sys.exit(main())
