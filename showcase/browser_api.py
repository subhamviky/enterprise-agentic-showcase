"""What the website runs in the visitor's browser: the showcase's own modules, called with JSON.

The same functions run in ordinary Python when the site is built (for the results shown before anyone edits
anything) and in the tests, so the page and the code cannot disagree. Standard library only.
"""
from __future__ import annotations

import json
from decimal import Decimal, InvalidOperation

from showcase import matching
from showcase.tools import run


def reconcile(rows: list[dict], limit: str) -> dict:
    """Classify statement rows against a write-off limit."""
    try:
        value = Decimal(str(limit).strip())
    except InvalidOperation:
        return {"error": "The write-off limit is not a number."}
    if not value.is_finite() or value < 0:
        return {"error": "The write-off limit must be zero or more."}
    result = matching.classify(rows, value)
    counts: dict[str, int] = {}
    for row in result:
        kind = row["outcome"].split(":")[0].split(" (")[0]
        counts[kind] = counts.get(kind, 0) + 1
    return {"rows": result, "counts": counts}


def read_csv(text: str) -> dict:
    """The rows of an uploaded statement, or why it cannot be used."""
    try:
        return {"rows": matching.parse_csv(text.removeprefix("\ufeff"))}
    except ValueError as error:
        return {"error": f"Could not use that file ({error})."}


FUNCTIONS = {"reconcile": reconcile, "read_csv": read_csv, "tool": run}


def call(name: str, arguments: str) -> str:
    """The one entry point the page uses: a function name and its arguments as JSON, and JSON back."""
    return json.dumps(FUNCTIONS[name](**json.loads(arguments)))
