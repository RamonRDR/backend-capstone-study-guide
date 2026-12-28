"""Check the visual identity with the Python standard library."""
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
from xml.etree import ElementTree as ET

from scripts.validate import ROOT, confined_regular

ASSETS = Path("docs/assets")
HUB = ASSETS / "learning-hub"
LANG = ASSETS / "language-badges"
PROVENANCE = Path("docs/assets/provenance.json")
LOCALES = ("en", "pt-br", "es")
LOC_READMES = ("README.md", "README.pt-BR.md", "README.es.md")
BADGES = dict(zip(LOCALES, ("Study Capstone", "Estude Capstone", "Estudia Capstone")))
OWN = {
    "logo": (1000, 300),
    "logo-mark": (384, 384),
    "logo-mark-light": (384, 384),
    "logo-mark-mono-dark": (384, 384),
    "logo-mark-mono-light": (384, 384),
    "banner": (1280, 400),
    "repository-preview": (1280, 640),
    "study-guide-card": (640, 400),
    **{f"study-backend-capstone-{locale}": (207, 34) for locale in LOCALES},
}
SHARED = {
    HUB / f"{prefix}-{locale}.svg"
    for prefix in ("badge", "study-python", "study-git", "study-sql", "study-terminal",
                   "study-http-api", "study-fastapi", "study-software-testing")
    for locale in LOCALES
} | {LANG / f"language-{locale}-v2.svg" for locale in LOCALES}
LEGACY_TEXT = {p for p in SHARED if p.parent == LANG or p.stem.startswith("study-python-")}
SVG = "{http://www.w3.org/2000/svg}"
ELEMENTS = set("svg title g path rect circle ellipse polygon defs clipPath".split())
ATTRIBUTES = set(("width height viewBox role aria-label aria-labelledby id fill stroke "
                  "stroke-width stroke-linecap stroke-linejoin clip-path transform "
                  "d points x y cx cy r rx ry").split())
LEGACY_ATTRIBUTES = {"font-family", "font-size", "font-weight", "text-anchor"}
LOCAL_PAINT = re.compile(r"url\(#([A-Za-z_][\w-]*)\)")
MARKDOWN_LINK = re.compile(r"\]\(([^)]+)\)")


def parse_svg(data, size, legacy_text=False):
    if b"<!" in data or b"<?" in data:
        raise ValueError("SVG declarations and processing instructions are forbidden")
    root = ET.fromstring(data.decode("utf-8"))
    if root.tag != SVG + "svg" or root.get("role") != "img":
        raise ValueError("expected an SVG image")
    width, height = size
    if (root.get("width"), root.get("height"), root.get("viewBox")) != (
        str(width), str(height), f"0 0 {width} {height}"
    ):
        raise ValueError("SVG dimensions or viewBox differ")
    titles = root.findall(SVG + "title")
    if len(titles) != 1 or not (titles[0].text or "").strip():
        raise ValueError("expected one non-empty SVG title")
    title = titles[0]
    if root.get("aria-labelledby") and root.get("aria-labelledby") != title.get("id"):
        raise ValueError("SVG title reference differs")
    allowed_elements = ELEMENTS | {"text"} if legacy_text else ELEMENTS
    allowed_attrs = ATTRIBUTES | LEGACY_ATTRIBUTES if legacy_text else ATTRIBUTES
    ids = {element.get("id") for element in root.iter() if element.get("id")}
    for element in root.iter():
        if element.tag not in {SVG + name for name in allowed_elements}:
            raise ValueError(f"forbidden SVG element {element.tag.rsplit('}', 1)[-1]}")
        for attr, value in element.attrib.items():
            if attr not in allowed_attrs or "\\" in value:
                raise ValueError(f"forbidden SVG attribute {attr}")
            if attr in {"fill", "stroke", "clip-path"} and "(" in value:
                match = LOCAL_PAINT.fullmatch(value)
                if not match or match[1] not in ids:
                    raise ValueError("SVG reference must point to a local ID")
    return root, title.text


def png_size(data):
    if len(data) < 33 or data[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        raise ValueError("invalid PNG header")
    return struct.unpack_from(">II", data, 16)


def card_metrics(root):
    manifest = json.loads((root / "curriculum/manifest.json").read_text(encoding="utf-8"))
    quizzes = json.loads((root / "assessments/quizzes.json").read_text(encoding="utf-8"))
    entries = [
        item for module in manifest["modules"] for item in module["entries"]
        if item["status"] == "published"
    ]
    return {
        "Modules": len(manifest["modules"]),
        "Entries": len(entries),
        "Projects": sum(item["type"] == "project" for item in entries),
        "Quizzes": len(quizzes),
    }


def check_card(svg, title, metrics):
    labels = [node.get("aria-label") for node in svg if node.get("aria-label")]
    expected = [value for label, count in metrics.items() for value in (str(count), label)]
    start = labels.index("Modules") - 1 if "Modules" in labels else -1
    if start < 0 or labels[start:start + len(expected)] != expected:
        raise ValueError("card counts differ from the curriculum")
    alt = ", ".join(f"{count} {label.lower()}" for label, count in metrics.items())
    if title != f"Backend Capstone Study Guide — {alt}":
        raise ValueError("card title counts differ from the curriculum")


def validate(root=ROOT):
    provenance = json.loads((root / PROVENANCE).read_text(encoding="utf-8"))
    own = {HUB / f"{name}.{ext}": size for name, size in OWN.items() for ext in ("svg", "png")}
    expected = set(own) | SHARED | {HUB / name for name in LOC_READMES}
    present = {p.relative_to(root) for directory in (HUB, LANG) for p in (root / directory).iterdir()}
    errors = [f"{path}: missing asset" for path in sorted(expected - present)]
    errors.extend(f"{path}: unexpected asset" for path in sorted(present - expected))
    metrics = card_metrics(root)
    for key, paths in (("ownExports", set(own)), ("sharedCopies", SHARED)):
        hashes = provenance[key]
        if set(hashes) != {p.as_posix() for p in paths}:
            errors.append(f"{key}: provenance inventory differs")
        for path in sorted(paths & present):
            try:
                if not confined_regular(root, path.as_posix()):
                    raise ValueError("unsafe asset path")
                data = (root / path).read_bytes()
                if hashlib.sha256(data).hexdigest() != hashes.get(path.as_posix()):
                    raise ValueError("SHA-256 differs from provenance")
                size = own.get(path, (207, 34))
                if path.suffix == ".png":
                    if png_size(data) != size:
                        raise ValueError("PNG dimensions differ")
                    continue
                svg, title = parse_svg(data, size, path in LEGACY_TEXT)
                if path.stem.startswith("study-backend-capstone-"):
                    locale = path.stem.removeprefix("study-backend-capstone-")
                    if title != BADGES[locale]:
                        raise ValueError("study badge title differs from the locale")
                if path.stem == "study-guide-card":
                    check_card(svg, title, metrics)
            except (OSError, UnicodeError, ValueError, ET.ParseError) as exc:
                errors.append(f"{path}: {exc}")

    if all(HUB / name in present for name in LOC_READMES):
        documents = [(root / HUB / name).read_text(encoding="utf-8") for name in LOC_READMES]
        targets = [MARKDOWN_LINK.findall(document) for document in documents]
        if not all(links == targets[0] for links in targets):
            errors.append("asset README links differ across locales")
        required = {p.name for p in own}
        if not required <= set(targets[0]):
            errors.append("asset README does not link every original export")
    return errors


def main():
    try:
        errors = validate()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors = [f"asset inventory could not be read: {exc}"]
    for error in errors:
        print(error, file=sys.stderr)
    print(f"Visual identity: {len(OWN) * 2} original exports, {len(SHARED)} shared badges; {len(errors)} errors.")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
