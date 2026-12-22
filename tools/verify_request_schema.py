"""Check that the builders' schemas are the files at their pinned commits.

    python tools/verify_request_schema.py OWNER/REPO=CHECKOUT [OWNER/REPO=CHECKOUT ...]

Each data/<builder>/source.json names a repository, a commit and a path. Every pinned
repository needs a git checkout that holds the commit (CI fetches it).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILDERS = {"request_builder": "a2c-request.schema.json", "config_builder": "e2a-config.schema.json"}


def main(args: list[str]) -> int:
    checkouts = dict(a.split("=", 1) for a in args)
    failed = 0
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
