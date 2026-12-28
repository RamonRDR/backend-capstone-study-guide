"""A reference consumer of this guide (ADR-0007). Standard library and Git only.

It shows how a site can use the content of one approved commit without trusting it:

    python -m scripts.consumer lock REPOSITORY COMMIT        print the lock of a commit
    python -m scripts.consumer check REPOSITORY LOCK         check the commit of a lock
    python -m scripts.consumer activate REPOSITORY LOCK STORE
    python -m scripts.consumer rollback STORE

The lock is kept by the consumer, outside this repository. The snapshot is read
from the Git objects and never from a checkout, and nothing in it is executed. The
contract, the schema and the validators are the consumer's own copies.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from scripts.assessments import COUNTS, data_errors, page_errors, pages
from scripts.pages import lesson_errors, published, reference_errors
from scripts.projects import project_errors
from scripts.validate import ROOT
from scripts.validate_curriculum import (parse_json, same_json, validate_manifest,
                                         windows_reserved_component)

CONTRACT = "integration/contract.json"
LOCK_VERSION = 1
SHA1 = re.compile(r"[0-9a-f]{40}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
SAFE_PATH = re.compile(r"[A-Za-z0-9._/-]+\Z")
# Windows allows 260 in a full path: this leaves room for the store and the SHA.
MAX_PATH_LENGTH = 150
MODES = {"100644", "100755"}
MAX_FILES = 5000
MAX_FILE_BYTES = 2_000_000
MAX_TOTAL_BYTES = 50_000_000


class Refused(Exception):
    """The snapshot, the lock or the store is not acceptable, and the message says why."""


def trusted(name):
    """Read a file of the consumer itself, never of the snapshot."""
    return (ROOT / name).read_bytes().decode("utf-8").replace("\r\n", "\n")


def git(repository, *arguments):
    process = subprocess.run(["git", "--no-replace-objects", "-C", str(repository), *arguments],
                             capture_output=True, timeout=120)
    if process.returncode != 0:
        raise Refused("git " + arguments[0] + " failed: "
                      + process.stderr.decode("utf-8", "replace").strip())
    return process.stdout


def path_error(path):
    """Accept only plain relative paths that work on every system."""
    parts = path.split("/")
    return (not SAFE_PATH.match(path) or len(path) > MAX_PATH_LENGTH or "" in parts
            or any(part.endswith(".") for part in parts)  # also "." and ".."; Windows removes a final dot
            or ".git" in [part.lower() for part in parts]
            or windows_reserved_component(path) is not None)


def tree_of(repository, commit):
    """Require the full ID of a commit, never a branch or a tag. Return the ID of its tree."""
    if not isinstance(commit, str) or not SHA1.match(commit):
        raise Refused("the commit must be a full SHA of 40 characters")
    if git(repository, "cat-file", "-t", commit).strip() != b"commit":
        raise Refused("the SHA is not a commit")
    return git(repository, "rev-parse", commit + "^{tree}").decode("ascii").strip()


def read_blobs(repository, commit):
    """Return {path: (blob, bytes)} for the frozen paths. Only regular files are accepted."""
    frozen = parse_json(trusted(CONTRACT))["frozenPaths"]
    listing = git(repository, "ls-tree", "-r", "-l", "-z", "--full-tree", commit, "--", *frozen)
    names, total = {}, 0
    for line in filter(None, listing.split(b"\0")):
        details, _, path = line.partition(b"\t")
        mode, _, blob, size = details.decode("ascii").split()
        path = path.decode("utf-8", "replace")
        if mode not in MODES:
            raise Refused(path + ": only regular files are accepted, not links or submodules")
        if path_error(path):
            raise Refused(repr(path) + ": unsafe path")
        # The sizes are checked before any content is read.
        if not size.isdigit() or int(size) > MAX_FILE_BYTES:
            raise Refused(path + ": missing or too large")
        total += int(size)
        names[path] = blob
    if len(names) > MAX_FILES:
        raise Refused("too many files")
    if total > MAX_TOTAL_BYTES:
        raise Refused("the files are too large together")
    # Folders count too: Windows joins "m00" and "M00" in one.
    spellings = {path[:end] for path in names for end, letter in enumerate(path + "/") if letter == "/"}
    if len({path.casefold() for path in spellings}) != len(spellings):
        raise Refused("two paths differ only by capital letters")
    process = subprocess.run(["git", "--no-replace-objects", "-C", str(repository), "cat-file",
                              "--batch"], input="\n".join(names.values()).encode("ascii") + b"\n",
                             capture_output=True, timeout=120)
    if process.returncode != 0:
        raise Refused("the content could not be read")
    files, output, position = {}, process.stdout, 0
    for path, blob in names.items():
        end = output.index(b"\n", position)
        header = output[position:end].decode("ascii").split(" ")
        if header[:2] != [blob, "blob"]:
            raise Refused(path + ": missing")
        content = output[end + 1:end + 1 + int(header[2])]
        files[path] = (blob, content)
        position = end + 2 + int(header[2])
    return files


def record(blob, content):
    return {"blob": blob, "sha256": hashlib.sha256(content).hexdigest(), "size": len(content)}


def make_lock(repository, commit):
    """Describe one commit. A person reviews the content before a lock is approved."""
    tree = tree_of(repository, commit)
    return {"lockVersion": LOCK_VERSION, "guide": parse_json(trusted(CONTRACT))["guide"],
            "commit": commit, "tree": tree,
            "files": {path: record(blob, content) for path, (blob, content)
                      in sorted(read_blobs(repository, commit).items())}}


def check_lock(lock):
    """Require the exact structure of a lock."""
    if not isinstance(lock, dict) or set(lock) != {"lockVersion", "guide", "commit", "tree", "files"}:
        raise Refused("the lock has missing or unknown fields")
    if not same_json(lock["lockVersion"], LOCK_VERSION):
        raise Refused("unknown lock version")
    if lock["guide"] != parse_json(trusted(CONTRACT))["guide"]:
        raise Refused("the lock is for another guide")
    if not all(isinstance(lock[key], str) and SHA1.match(lock[key]) for key in ("commit", "tree")):
        raise Refused("the lock needs full SHAs")
    if not isinstance(lock["files"], dict) or not lock["files"]:
        raise Refused("the lock has no files")
    for path, details in lock["files"].items():
        if (path_error(path) or not isinstance(details, dict)
                or set(details) != {"blob", "sha256", "size"}
                or not isinstance(details["blob"], str) or not SHA1.match(details["blob"])
                or not isinstance(details["sha256"], str) or not SHA256.match(details["sha256"])
                or type(details["size"]) is not int):
            raise Refused(repr(path) + ": invalid entry in the lock")


def check_files(lock, files):
    """Require exactly the files of the lock. files maps paths to bytes."""
    missing, extra = lock["files"].keys() - files.keys(), files.keys() - lock["files"].keys()
    if missing or extra:
        raise Refused("missing or extra files: " + ", ".join(sorted(missing | extra)[:5]))
    for path, content in files.items():
        blob = hashlib.sha1(b"blob %d\0" % len(content) + content, usedforsecurity=False).hexdigest()
        if record(blob, content) != lock["files"][path]:
            raise Refused(path + ": the content is not the approved one")


class Snapshot(dict):
    """The texts of a snapshot, read in the same way as the files of the disk."""

    __call__ = dict.__getitem__

    def under(self, folder):
        return sorted(path.removeprefix(folder + "/") for path in self if path.startswith(folder + "/"))


def page_and_data_errors(manifest, data, read):
    """Compare every page of a valid manifest with the rules, and the pages of the assessments with their data."""
    entries = {entry["id"]: entry for module in manifest["modules"] for entry in module["entries"]}
    errors = lesson_errors(published(manifest, "lesson"), read)
    errors += reference_errors(published(manifest, "reference-category"), read)
    for project in published(manifest, "project"):
        errors += project_errors(project["id"].split(".")[1], read)
    problems = data_errors(data, entries, read)
    return errors + (problems or page_errors(pages(data, entries, read), read))


def check_content(files):
    """Validate the data with the consumer's own contract, schema and validators."""
    try:
        contents = Snapshot((path, content.decode("utf-8")) for path, content in files.items())
        contract = parse_json(trusted(CONTRACT))
        if not same_json(parse_json(contents[CONTRACT]), contract):
            raise Refused("the contract is not the one that this consumer knows")
        schema = parse_json(trusted(contract["manifestSchema"]))
        if not same_json(parse_json(contents[contract["manifestSchema"]]), schema):
            raise Refused("the schema is not the one that this consumer knows")
        data = {kind: parse_json(contents["assessments/" + kind + ".json"]) for kind in COUNTS}
        manifest = parse_json(contents[contract["manifest"]])
        errors = validate_manifest(manifest, schema, contents, contents)
        if not errors and manifest["status"] != "published":
            errors = ["the guide is not complete"]
        errors = errors or page_and_data_errors(manifest, data, contents)
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, RecursionError) as error:
        raise Refused(f"invalid data: {type(error).__name__}: {error}") from error
    if errors:
        raise Refused("invalid content: " + "; ".join(errors[:5]))


def check(repository, lock):
    """Return {path: bytes} of an approved commit, or raise Refused."""
    check_lock(lock)
    if tree_of(repository, lock["commit"]) != lock["tree"]:
        raise Refused("the tree is not the approved one")
    files = {path: content for path, (_, content) in read_blobs(repository, lock["commit"]).items()}
    check_files(lock, files)
    check_content(files)
    return files


def read_state(store):
    """Return the active and the previous commit of the store."""
    path = store / "state.json"
    if not path.exists():
        return {"active": None, "previous": None}
    state = parse_json(path.read_text(encoding="utf-8"))
    if (not isinstance(state, dict) or set(state) != {"active", "previous"}
            or not all(v is None or isinstance(v, str) and SHA1.match(v) for v in state.values())):
        raise Refused("the state of the store is damaged")
    return state


def write_state(store, state):
    """Change the active commit in one step, so a reader never sees half of a change."""
    temporary = store / "state.json.new"
    temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, store / "state.json")


def check_stored(store, commit):
    """Check again a snapshot that is already in the store."""
    folder = store / commit
    try:
        lock = parse_json((store / (commit + ".lock.json")).read_text(encoding="utf-8"))
        check_lock(lock)
        if lock["commit"] != commit:
            raise Refused("the stored lock is for another commit")
        found = list(folder.rglob("*"))
        if folder.is_symlink() or any(path.is_symlink() for path in found):
            raise Refused("the stored snapshot has links")
        files = {path.relative_to(folder).as_posix(): path.read_bytes()
                 for path in found if path.is_file()}
    except (OSError, ValueError) as error:
        raise Refused("the stored snapshot cannot be read") from error
    check_files(lock, files)
    check_content(files)


def activate(repository, lock, store):
    """Check everything first, then store the snapshot and make it the active one."""
    files = check(repository, lock)
    store.mkdir(parents=True, exist_ok=True)
    state, commit = read_state(store), lock["commit"]
    if state["active"] == commit:
        check_stored(store, commit)
        return state
    if not (store / commit).exists():
        partial = store / (commit + ".partial")
        if partial.exists():
            shutil.rmtree(partial)
        for path, content in files.items():
            target = partial.joinpath(*path.split("/"))
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        (store / (commit + ".lock.json")).write_text(json.dumps(lock, indent=2) + "\n",
                                                     encoding="utf-8")
        partial.rename(store / commit)
    check_stored(store, commit)
    state = {"active": commit, "previous": state["active"]}
    write_state(store, state)
    return state


def rollback(store):
    """Make the previous snapshot the active one again, after a new check."""
    state = read_state(store)
    if state["previous"] is None:
        raise Refused("there is no previous snapshot")
    check_stored(store, state["previous"])
    state = {"active": state["previous"], "previous": state["active"]}
    write_state(store, state)
    return state


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Consume one approved commit of the guide.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, places in (("lock", ("repository", "commit")), ("check", ("repository", "lock")),
                         ("activate", ("repository", "lock", "store")), ("rollback", ("store",))):
        command = commands.add_parser(name)
        for place in places:
            command.add_argument(place, type=str if place == "commit" else Path)
    options = parser.parse_args(arguments)
    try:
        if options.command == "lock":
            print(json.dumps(make_lock(options.repository, options.commit), indent=2))
            return 0
        if options.command == "rollback":
            state = rollback(options.store)
        else:
            lock = parse_json(options.lock.read_text(encoding="utf-8"))
            if options.command == "check":
                files = check(options.repository, lock)
                print(f"Accepted: {len(files)} files of {lock['commit']}")
                return 0
            state = activate(options.repository, lock, options.store)
    except (Refused, OSError, ValueError) as error:
        print(f"Refused: {error}", file=sys.stderr)
        return 1
    print(f"Active: {state['active']}\nPrevious: {state['previous']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
