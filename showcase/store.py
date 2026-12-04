"""Read-only access to the recordings in data/recordings. Nothing here writes anything."""
import json
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "recordings"


@lru_cache(maxsize=None)
def recording(name: str) -> dict:
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def interaction(item_id: str) -> dict:
    return next(i for i in recording("assistant_standins")["items"] if i["id"] == item_id)
