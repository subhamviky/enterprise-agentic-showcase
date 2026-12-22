"""Check that the request builder's schema is the file at the pinned a2c-framework commit.

    python tools/verify_request_schema.py A2C_CHECKOUT

A2C_CHECKOUT is a git checkout of a2c-framework that holds the pinned commit (CI fetches it).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "request_builder"


def main(checkout: str) -> int:
    pin = json.loads((DATA / "source.json").read_text(encoding="utf-8"))
    pinned = subprocess.run(["git", "-C", checkout, "show", f"{pin['commit']}:{pin['path']}"],
                            capture_output=True, check=True).stdout
    copy = (DATA / "a2c-request.schema.json").read_bytes()
    if pinned != copy:
        print(f"the copy differs from {pin['repo']}@{pin['commit'][:7]}:{pin['path']}")
        return 1
    if hashlib.sha256(copy).hexdigest() != pin["sha256"]:
        print("source.json's sha256 does not match the copy")
        return 1
    print(f"request schema matches {pin['repo']}@{pin['commit'][:7]} ({pin['release']})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
