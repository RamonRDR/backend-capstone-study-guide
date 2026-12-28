"""The version of a delivery is the same in the code, the contract, the changelog and the tag. No database is needed."""
import json

import pytest

from app import __version__
from tools.version import ROOT, disagreements, notes

CHANGELOG = "# Changelog\n\n## 1.2.0, 2027-01-10\n\n- New.\n\n## 1.1.0, 2027-01-03\n\n- Old.\n"


def test_this_version_is_the_same_everywhere():
    contract = json.loads((ROOT / "contract.json").read_text(encoding="utf-8"))
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert disagreements(__version__, contract, changelog, "v" + __version__) == []


@pytest.mark.parametrize(("contract", "changelog", "tag", "place"), [
    ("1.1.0", CHANGELOG, "v1.2.0", "contract.json"),
    ("1.2.0", CHANGELOG.replace("1.2.0", "1.3.0"), "v1.2.0", "CHANGELOG.md"),
    ("1.2.0", "# Changelog\n", "v1.2.0", "CHANGELOG.md"),
    ("1.2.0", CHANGELOG, "v1.2.1", "the tag"),
    ("1.2.0", CHANGELOG, "1.2.0", "the tag"),
])
def test_one_place_that_was_forgotten(contract, changelog, tag, place):
    found = disagreements("1.2.0", {"info": {"version": contract}}, changelog, tag)
    assert len(found) == 1 and place in found[0]


def test_the_notes_are_only_of_the_newest_version():
    assert notes(CHANGELOG) == "- New."
