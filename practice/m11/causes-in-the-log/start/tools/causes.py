# This file has defects on purpose. It belongs to a challenge.
"""Group the failures of the log by their cause.

    python tools/causes.py service.log

A failure is a request with a status from 500 on. Its number joins it to the line that says why.
"""
import json
import sys
from collections.abc import Iterable


def cause_of(entry: dict) -> str:
    return f"{entry['error']} at {entry['where']}" if entry["event"] == "defect" else entry["reason"]


def causes(lines: Iterable[str]) -> list[dict]:
    """One item for each cause, and the one with more requests first."""
    groups: dict[str, dict] = {}
    cause = "unknown"
    for line in lines:
        entry = json.loads(line)
        if entry["event"] in ("defect", "database unavailable"):
            cause = cause_of(entry)
        elif entry["event"] == "request" and entry["status"] >= 500:
            group = groups.setdefault(cause, {
                "cause": cause, "requests": 0, "people": 0, "routes": [], "first": entry["time"], "last": entry["time"]})
            group["requests"] += 1
            group["people"] += "user" in entry
            group["routes"] = sorted({*group["routes"], entry["route"]})
            group["last"] = entry["time"]
    return sorted(groups.values(), key=lambda one: (-one["requests"], one["first"]))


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
