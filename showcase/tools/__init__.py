"""The website's interactive tools: algorithms, API requests, configuration, and A2C requests and commands.

Each tool is a small module that draws itself as HTML from a state. The website builds every ready-made starting
point with it, and the reader's browser runs the same module after an edit (see tools/website/builders.py and
web/assets/js/tool.js). Standard library only.

A tool has:
  STARTS  {id: {link parameter: value}}: the starting points, each with its own link
  start(id) -> state
  show(state, name=None, value=None) -> {"form", "out", "summary"}: apply one edit to the state, then draw
"""
from __future__ import annotations

import json
from importlib import import_module

NAMES = ("algorithms", "api", "config", "request", "command")


def tool(name: str):
    if name not in NAMES:
        raise ValueError(name)
    return import_module(f"showcase.tools.{name}")


def run(name: str, state: str, field: str | None = None, value=None) -> dict:
    """One edit. The state travels as text, so the browser hands it back exactly as Python wrote it."""
    current = json.loads(state)
    shown = tool(name).show(current, field, value)
    return {**shown, "state": json.dumps(current)}


def opened(name: str, start: str) -> dict:
    """A ready-made starting point, drawn."""
    module = tool(name)
    state = module.start(start)
    shown = module.show(state)
    return {**shown, "state": json.dumps(state), "link": module.STARTS[start]}
