"""Compare the contract of the code with the one that was promised to the clients.

    python tools/contract.py          list the breaking changes, and end with 1 when there is any
    python tools/contract.py save     promise the contract of today: contract.json changes, and the review sees it
"""
import json
import sys
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMISED = ROOT / "contract.json"
sys.path.insert(0, str(ROOT))


def current() -> dict:
    from app.main import create_app
    from app.settings import PREFIX, Settings
    return create_app(Settings(PREFIX + "nobody@127.0.0.1/none")).openapi()  # it only describes, and never connects


def shape(contract: dict, schema: dict) -> dict:
    """Follow a reference to the schema that it names."""
    return contract["components"]["schemas"][schema["$ref"].rpartition("/")[2]] if "$ref" in schema else schema


def body(contract: dict, content: dict) -> dict:
    return shape(contract, next(iter(content.values()))["schema"]) if content else {}


def lost(old: dict, new: dict, label: str) -> Iterator[str]:
    yield from (f"{label} {name} is gone" for name in old if name not in new)


def value_of(schema: dict) -> dict:
    """An optional value is written as "this or null". Return the part that is not null."""
    return next((one for one in schema.get("anyOf", []) if one.get("type") != "null"), schema)


def accepts_less(old: dict, new: dict, label: str, name: str) -> Iterator[str]:
    """A value that a client sends today: another type, a limit that is harder, or a choice that is gone."""
    old, new = value_of(old), value_of(new)
    if old.get("type") != new.get("type"):
        yield f"{label}: the type of {name} changed"
        return
    for limit, harder in (("maximum", -1), ("maxLength", -1), ("minimum", 1), ("minLength", 1)):
        was, now = old.get(limit), new.get(limit)
        if now is not None and (was is None or (now - was) * harder > 0):
            yield f"{label}: the {limit} of {name} is now {now}"
    if "enum" in new:
        yield from (f"{label}: {name} does not accept {value} any more" for value in old.get("enum", []) if value not in new["enum"])


def asks_more(old: dict, new: dict, label: str) -> Iterator[str]:
    """What a client sends today must still be accepted tomorrow."""
    before, after = old.get("properties", {}), new.get("properties", {})
    yield from lost(before, after, label + ": the field")
    for name in new.get("required", []):
        if name not in old.get("required", []):
            yield f"{label}: the field {name} is now required"
    for name in before.keys() & after.keys():
        yield from accepts_less(before[name], after[name], label, name)


def answers_less(old_contract: dict, old: dict, new_contract: dict, new: dict, label: str) -> Iterator[str]:
    """What a client reads today must still be there, also inside the items of a list."""
    old, new = shape(old_contract, old), shape(new_contract, new)
    before, after = old.get("properties", {}), new.get("properties", {})
    yield from lost(before, after, label + ": the field")
    for name in before.keys() & after.keys():
        if before[name].get("type") != after[name].get("type"):
            yield f"{label}: the type of {name} changed"
        elif "items" in before[name]:
            yield from answers_less(old_contract, before[name]["items"], new_contract, after[name]["items"], f"{label}: {name}")


def breaking_changes(old: dict, new: dict) -> list[str]:
    found = []
    for path, methods in old["paths"].items():
        for method, was in methods.items():
            label = f"{method.upper()} {path}"
            now = new["paths"].get(path, {}).get(method)
            if now is None:
                found.append(label + " is gone")
                continue
            known = {(one["in"], one["name"]): one for one in was.get("parameters", [])}
            for one in now.get("parameters", []):
                before = known.get((one["in"], one["name"]), {})
                if one.get("required") and not before.get("required"):
                    found.append(f"{label}: {one['name']} is now required")
                if before:
                    found += accepts_less(before["schema"], one["schema"], label, one["name"])
            if "security" in now and "security" not in was:
                found.append(label + " now asks for a login")
            found += asks_more(body(old, was.get("requestBody", {}).get("content", {})),
                               body(new, now.get("requestBody", {}).get("content", {})), label)
            found += lost(was["responses"], now["responses"], label + ": the status")
            for status in was["responses"].keys() & now["responses"].keys():
                found += answers_less(old, body(old, was["responses"][status].get("content", {})),
                                      new, body(new, now["responses"][status].get("content", {})), f"{label} {status}")
    return sorted(set(found))


def main() -> int:
    if sys.argv[1:] == ["save"]:
        PROMISED.write_text(json.dumps(current(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("The contract was saved.")
        return 0
    if sys.argv[1:]:
        raise SystemExit(__doc__)
    found = breaking_changes(json.loads(PROMISED.read_text(encoding="utf-8")), current())
    print("\n".join(found + [f"{len(found)} breaking change(s)."]))
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())
