"""Check that the builders' schemas are the files at their pinned commits.

    python tools/verify_request_schema.py OWNER/REPO=CHECKOUT [OWNER/REPO=CHECKOUT ...]
    python tools/verify_request_schema.py --pins      # print "OWNER/REPO COMMIT", one per pin

Each data/<builder>/source.json names a repository, a commit and a path; the API builder's
data/api_builder/source.json names one per finance service, with several files each. The pages'
pinned file sets (data/providers/, data/algorithms/) name one repository and commit with several
files each. data/website/evidence.json names files and the words quoted from them. Every pinned repository needs a git checkout that holds the commit (CI fetches it).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILDERS = {"request_builder": "a2c-request.schema.json", "config_builder": "e2a-config.schema.json"}
FILE_SETS = ("providers", "algorithms")     # one repository and commit, several files each


def _api_pins() -> list[dict]:
    return json.loads((ROOT / "data" / "api_builder" / "source.json").read_text(encoding="utf-8"))["services"]


def pins() -> list[tuple[str, str]]:
    out = [(json.loads((ROOT / "data" / f / "source.json").read_text(encoding="utf-8"))["repo"],
            json.loads((ROOT / "data" / f / "source.json").read_text(encoding="utf-8"))["commit"]) for f in BUILDERS]
    out += [(s["repo"], s["commit"]) for s in _api_pins()]
    out += [(_file_set(f)["repo"], _file_set(f)["commit"]) for f in FILE_SETS]
    out += [(s["repo"], s["commit"]) for s in evidence()["sources"].values()]
    return list(dict.fromkeys(out))


def evidence() -> dict:
    return json.loads((ROOT / "data" / "website" / "evidence.json").read_text(encoding="utf-8"))


def quotes(data: dict) -> list[tuple[str, str]]:
    """(source, words) for every quote the website's evidence rests on."""
    entries = [*data["results"], *data["aidlc"].values(), *({**s, "source": "a2c"} for s in data["services"])]
    return [(e["source"], q) for e in entries for q in e["quotes"]]


def _check_quotes(checkouts: dict) -> int:
    data, failed = evidence(), 0
    for name, s in data["sources"].items():
        wanted = [q for source, q in quotes(data) if source == name]
        if s["repo"] not in checkouts:
            print(f"evidence/{name}: no checkout given for {s['repo']}")
            failed += 1
            continue
        text = subprocess.run(["git", "-C", checkouts[s["repo"]], "show", f"{s['commit']}:{s['path']}"],
                              capture_output=True, check=True).stdout.decode("utf-8")
        for q in (q for q in wanted if q not in text):
            print(f"evidence/{name}: not in {s['repo']}@{s['commit'][:7]}:{s['path']}: {q!r}")
            failed += 1
        print(f"evidence/{name}: {len(wanted)} quotes checked")
    return failed


def _file_set(folder: str) -> dict:
    return json.loads((ROOT / "data" / folder / "source.json").read_text(encoding="utf-8"))


def _check_file_sets(checkouts: dict) -> int:
    failed = 0
    for folder in FILE_SETS:
        pin = _file_set(folder)
        if pin["repo"] not in checkouts:
            print(f"{folder}: no checkout given for {pin['repo']}")
            failed += 1
            continue
        for name, f in pin["files"].items():
            pinned = subprocess.run(["git", "-C", checkouts[pin["repo"]], "show", f"{pin['commit']}:{f['path']}"],
                                    capture_output=True, check=True).stdout
            copy = (ROOT / "data" / folder / name).read_bytes()
            if pinned != copy:
                print(f"{folder}/{name}: the copy differs from {pin['repo']}@{pin['commit'][:7]}:{f['path']}")
                failed += 1
            elif hashlib.sha256(copy).hexdigest() != f["sha256"]:
                print(f"{folder}/{name}: source.json's sha256 does not match the copy")
                failed += 1
            else:
                print(f"{folder}/{name}: matches {pin['repo']}@{pin['commit'][:7]}")
    return failed


def _check_api(checkouts: dict) -> int:
    failed = 0
    for service in _api_pins():
        if service["repo"] not in checkouts:
            print(f"api_builder/{service['id']}: no checkout given for {service['repo']}")
            failed += 1
            continue
        for name, f in service["files"].items():
            pinned = subprocess.run(["git", "-C", checkouts[service["repo"]], "show",
                                     f"{service['commit']}:{f['path']}"], capture_output=True, check=True).stdout
            copy = (ROOT / "data" / "api_builder" / service["id"] / name).read_bytes()
            where = f"api_builder/{service['id']}/{name}"
            if pinned != copy:
                print(f"{where}: the copy differs from {service['repo']}@{service['commit'][:7]}:{f['path']}")
                failed += 1
            elif hashlib.sha256(copy).hexdigest() != f["sha256"]:
                print(f"{where}: source.json's sha256 does not match the copy")
                failed += 1
            else:
                print(f"{where}: matches {service['repo']}@{service['commit'][:7]}")
    return failed


def main(args: list[str]) -> int:
    if args == ["--pins"]:
        for repo, commit in pins():
            print(repo, commit)
        return 0
    checkouts = dict(a.split("=", 1) for a in args)
    failed = _check_api(checkouts) + _check_file_sets(checkouts) + _check_quotes(checkouts)
    for folder, name in BUILDERS.items():
        data = ROOT / "data" / folder
        pin = json.loads((data / "source.json").read_text(encoding="utf-8"))
        if pin["repo"] not in checkouts:
            print(f"{folder}: no checkout given for {pin['repo']}")
            failed += 1
            continue
        pinned = subprocess.run(["git", "-C", checkouts[pin["repo"]], "show", f"{pin['commit']}:{pin['path']}"],
                                capture_output=True, check=True).stdout
        copy = (data / name).read_bytes()
        if pinned != copy:
            print(f"{folder}: the copy differs from {pin['repo']}@{pin['commit'][:7]}:{pin['path']}")
            failed += 1
        elif hashlib.sha256(copy).hexdigest() != pin["sha256"]:
            print(f"{folder}: source.json's sha256 does not match the copy")
            failed += 1
        else:
            print(f"{folder}: matches {pin['repo']}@{pin['commit'][:7]} ({pin['release']})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
