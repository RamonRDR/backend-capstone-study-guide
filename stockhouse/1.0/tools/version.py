"""The version is written in one place, app/__init__.py. Everything else must repeat it.

    python tools/version.py            check contract.json and CHANGELOG.md, and print the version
    python tools/version.py v0.6.0     check also the tag of a delivery
    python tools/version.py --notes    print what CHANGELOG.md says about this version
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import __version__  # noqa: E402

ENTRY = re.compile(r"^## (\d+\.\d+\.\d+), \d{4}-\d{2}-\d{2}$", re.M)


def disagreements(version: str, contract: dict, changelog: str, tag: str | None = None) -> list[str]:
    entries = ENTRY.findall(changelog)
    places = {"contract.json": contract["info"]["version"],
              "the first entry of CHANGELOG.md": entries[0] if entries else "nothing"}
    if tag is not None:
        places["the tag"] = tag.removeprefix("v") if tag.startswith("v") else f"{tag}, without the v"
    return [f"app/__init__.py says {version}, and {place} says {found}" for place, found in places.items() if found != version]


def notes(changelog: str) -> str:
    """The text of the first entry, which goes to the page of the delivery."""
    return ENTRY.split(changelog)[2].strip()


def main() -> None:
    if len(sys.argv) > 2:
        raise SystemExit(__doc__)
    argument = sys.argv[1] if len(sys.argv) == 2 else None
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    contract = json.loads((ROOT / "contract.json").read_text(encoding="utf-8"))
    wrong = disagreements(__version__, contract, changelog, None if argument == "--notes" else argument)
    if wrong:
        raise SystemExit("\n".join(wrong))
    print(notes(changelog) if argument == "--notes" else __version__)


if __name__ == "__main__":
    main()
