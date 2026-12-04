"""Display-only helpers. The recordings and the assistant's output are never changed."""
import re

UUID = re.compile(r"\b([0-9a-f]{8})-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{8}([0-9a-f]{4})\b")


def short_ids(text: str) -> str:
    """5e0c3b8a-1f2d-4c6e-9a7b-000000000002 -> 5e0c3b8a…0002 (the same ids stay readable, and distinct)."""
    return UUID.sub(lambda m: f"{m.group(1)}…{m.group(2)}", text)


def full_ids(text: str) -> list[str]:
    seen: list[str] = []
    for m in re.finditer(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", text):
        if m.group(0) not in seen:
            seen.append(m.group(0))
    return seen
