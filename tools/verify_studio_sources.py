"""Check catalog source paths and symbols against local checkouts. Never imports them."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "studio" / "catalog.json"
PINS = ROOT / "data" / "studio" / "studio_pins.json"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--e2a", type=Path, required=True)
    parser.add_argument("--orchestration", type=Path, required=True)
    parser.add_argument("--a2c", type=Path, required=True)
    args = parser.parse_args()
    roots = {
        "e2a-framework": args.e2a,
        "e2a-orchestration": args.orchestration,
        "a2c-framework": args.a2c,
    }
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    misses = []
    checked = 0
    for group in catalog["groups"]:
        for entry in group["entries"]:
            src = entry.get("source") or {}
            repo = src.get("repo")
            path = src.get("path")
            root = roots.get(repo)
            if not root or not path:
                misses.append(f"{entry.get('symbol')}: no checkout for {repo}")
                continue
            file_path = root / path
            if not file_path.is_file():
                misses.append(f"{entry.get('symbol')}: missing {path}")
                continue
            text = file_path.read_text(encoding="utf-8", errors="replace")
            names = [part.strip() for part in str(entry.get("symbol") or "").split("/")]
            for name in names:
                token = name.split("(")[0].strip()
                if token and token not in text:
                    misses.append(f"{entry.get('symbol')}: {token} not in {path}")
            checked += 1
    print(f"checked {checked} entries")
    if misses:
        for miss in misses:
            print("MISS", miss)
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
