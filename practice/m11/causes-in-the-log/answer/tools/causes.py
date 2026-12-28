"""Group the failures of the log by their cause.

    python tools/causes.py service.log

A failure is a request with a status from 500 on. Its number joins it to the line that says why.
"""
import json
import sys
from collections.abc import Iterable


def entries(lines: Iterable[str]) -> list[dict]:
    """The lines of the service. The rest of the file, such as a message of the server, is not JSON or has no event."""
    found = []
    for line in lines:
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if isinstance(entry, dict) and "event" in entry:
            found.append(entry)
    return found


def cause_of(entry: dict) -> str | None:
    if entry["event"] == "defect":
        return f"{entry['error']} at {entry['where']}"
    return entry["reason"] if entry["event"] == "database unavailable" else None


def causes(lines: Iterable[str]) -> list[dict]:
    """One item for each cause, and the one with more requests first."""
    known = entries(lines)
    # First every reason, and then the requests: with several copies, the order of the lines says nothing.
    reasons = {entry["request"]: cause_of(entry) for entry in known if cause_of(entry)}
    groups: dict[str, list[dict]] = {}
    for entry in known:
        if entry["event"] == "request" and entry["status"] >= 500:
            groups.setdefault(reasons.get(entry["request"], f"status {entry['status']}"), []).append(entry)
    result = [{
        "cause": cause,
        "requests": len(group),
        "people": len({entry["user"] for entry in group if "user" in entry}),
        "routes": sorted({entry["route"] for entry in group if "route" in entry}),
        "first": min(entry["time"] for entry in group),
        "last": max(entry["time"] for entry in group),
    } for cause, group in groups.items()]
    return sorted(result, key=lambda one: (-one["requests"], one["first"]))


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    with open(sys.argv[1], encoding="utf-8", errors="replace") as file:
        for one in causes(file):
            print(f"{one['requests']} requests, {one['people']} people, {one['first']} to {one['last']}")
            print(f"    {one['cause']}")
            print(f"    {', '.join(one['routes'])}")


if __name__ == "__main__":
    main()
