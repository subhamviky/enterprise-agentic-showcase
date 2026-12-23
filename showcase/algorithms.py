"""Capability-oriented algorithms: business questions answered by the pinned standalone kernel, run in this process.

data/algorithms/dsa_framework.py is a byte-for-byte copy of capability-oriented-dsa's zero-dependency
standalone edition at the commit in data/algorithms/source.json (tools/verify_request_schema.py
compares it with that commit). It is imported from that file and every answer on the page comes
from its single governed entry point, DSAFacade.execute(...): nothing here re-implements an
algorithm.

The page is organised by business question first (QUESTIONS), then by structure and algorithm
(catalogue()). The data is synthetic.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from types import ModuleType
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "algorithms"
MODULE = "showcase_dsa_kernel"
GH = "https://github.com/subhamviky/capability-oriented-dsa"


@lru_cache(maxsize=1)
def source() -> dict:
    return json.loads((DATA / "source.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def kernel() -> ModuleType:
    """The pinned standalone edition, imported from its file (registered first: its dataclasses need it)."""
    if MODULE in sys.modules:
        return sys.modules[MODULE]
    spec = importlib.util.spec_from_file_location(MODULE, DATA / "dsa_framework.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[MODULE] = module
    spec.loader.exec_module(module)
    return module


def pinned_url(path: str) -> str:
    return f"{GH}/blob/{source()['commit']}/{path}"


# ---------------------------------------------------------------------------- one governed call
def call(structure: str, capability: str, operation: str, state: Any, **args: Any) -> dict:
    """Run one operation through DSAFacade with validation_mode="result", so a refusal is a FAILURE result
    with a stable error code, not an exception. Returns a plain summary for the page."""
    dsa = kernel()
    result = dsa.DSAFacade().execute(structure_type=structure, capability=capability, operation=operation,
                                     state=state, config={"validation_mode": "result"}, **args)
    metrics = {k: v for k, v in asdict(result.metrics).items() if v and k != "elapsed_seconds"}
    return {"call": f"{structure} / {capability} / {operation}", "status": result.status.value, "data": result.data,
            "errors": [{"code": e.code, "message": e.message} for e in result.errors], "metrics": metrics}


def descriptor(structure: str, capability: str, operation: str) -> dict:
    d = kernel().build_default_registry().describe(structure, capability, operation)
    return {"time": d.time_complexity, "space": d.space_complexity, "mutates": d.mutates_state,
            "preconditions": list(d.preconditions), "postconditions": list(d.postconditions)}


def _graph(edges: list[tuple[str, str, float]], directed: bool) -> Any:
    dsa = kernel()
    graph = dsa.GraphState(directed=directed)
    for name in sorted({v for s, t, _ in edges for v in (s, t)}):
        call("GRAPH", "MUTATION", "ADD_VERTEX", graph, vertex_id=name, value=name)
    for s, t, w in edges:
        call("GRAPH", "MUTATION", "ADD_EDGE", graph, source=s, target=t, weight=w)
    return graph


# ---------------------------------------------------------------------------- the business questions
def band_lookup(scale: list[tuple[float, float]], quantity: float) -> dict:
    """Which band of a scale table does a quantity fall in? The first band whose upper limit is >= it."""
    r = call("SEQUENCE", "SEARCH", "LOWER_BOUND", kernel().SequenceState(scale), target=quantity,
             key=lambda row: row[0])
    if r["status"] == "FAILURE":
        answer = "Refused: " + r["errors"][0]["message"]
    elif r["data"] < len(scale):
        limit, rate = scale[r["data"]]
        answer = f"Band {r['data'] + 1} (up to {limit:g}): rate {rate:g}"
    else:
        answer = f"Above the last band (over {scale[-1][0]:g}): no rate defined"
    return {**r, "answer": answer}


def calculation_order(dependencies: list[tuple[str, str]]) -> dict:
    """In which order can dependent calculation items run? An edge A -> B means A first."""
    graph = _graph([(a, b, 1) for a, b in dependencies], directed=True)
    cycle = call("GRAPH", "QUERY", "HAS_CYCLE", graph)
    r = call("GRAPH", "QUERY", "TOPOLOGICAL_SORT", graph)
    answer = (" → ".join(r["data"]) if r["status"] == "SUCCESS"
              else "No valid order: the dependencies contain a cycle")
    return {**r, "answer": answer, "has_cycle": cycle["data"]}


def shared_scope(hierarchy: list[tuple[str | None, str]], left: str, right: str) -> dict:
    """Which level of a hierarchy covers two units? Their lowest common ancestor."""
    dsa = kernel()
    tree = dsa.TreeState()
    for parent, child in hierarchy:
        if parent is None:
            call("TREE", "MUTATION", "ADD_ROOT", tree, node_id=child, value=child)
        else:
            call("TREE", "MUTATION", "ADD_CHILD", tree, parent_id=parent, node_id=child, value=child)
    r = call("TREE", "QUERY", "LOWEST_COMMON_ANCESTOR", tree, left=left, right=right)
    chain = call("TREE", "QUERY", "ANCESTORS", tree, node_id=left)
    answer = (f"{r['data']} covers both {left} and {right}" if r["status"] == "SUCCESS"
              else f"No common level: {left} or {right} is not in the hierarchy")
    return {**r, "answer": answer, "ancestors": chain["data"]}


def cheapest_route(lanes: list[tuple[str, str, float]], origin: str, destination: str) -> dict:
    """What is the cheapest route between two locations? Dijkstra over lanes with costs."""
    r = call("GRAPH", "PATH", "DIJKSTRA", _graph(lanes, directed=True), source=origin, target=destination)
    if r["status"] == "SUCCESS":
        cost, path = r["data"]
        answer = f"{' → '.join(path)} at a cost of {cost:g}"
    elif r["status"] == "NOT_FOUND":
        answer = f"No route from {origin} to {destination}"
    else:
        answer = "Refused: " + r["errors"][0]["message"]
    return {**r, "answer": answer}


def most_urgent(items: list[tuple[str, str]], k: int) -> dict:
    """Which k work items are due first? The k smallest (due date, item) pairs, through a heap of size k."""
    r = call("SEQUENCE", "QUERY", "TOP_K", kernel().SequenceState(items), k=k, largest=False)
    answer = (", ".join(f"{item} (due {due})" for due, item in r["data"]) if r["status"] == "SUCCESS"
              else "Refused: " + r["errors"][0]["message"])
    return {**r, "answer": answer}


def duplicate_groups(records: list[tuple[str, ...]]) -> dict:
    """Which records describe the same party? Records sharing any key (e-mail, phone) are grouped."""
    r = call("UNION_FIND", "MUTATION", "GROUP_BY_KEYS", kernel().UnionFindState(), elements=records,
             keys=lambda rec: [k for k in rec[1:] if k], element_id=lambda rec: rec[0])
    groups = [[rec[0] for rec in g] for g in r["data"] or []]
    answer = (f"{len(groups)} parties: " + "; ".join(" + ".join(g) for g in groups)) if groups else "No records"
    return {**r, "answer": answer, "groups": groups}


def overlapping_periods(periods: list[tuple[int, int]]) -> dict:
    """Which validity periods overlap? Merged, the overlapping ones collapse into one interval."""
    r = call("SEQUENCE", "OPTIMIZATION", "MERGE_INTERVALS", kernel().SequenceState(periods))
    if r["status"] != "SUCCESS":
        answer = "Refused: " + r["errors"][0]["message"]
    elif len(r["data"]) == len(periods):
        answer = "No overlaps: every period stands alone"
    else:
        answer = f"{len(periods)} periods merge into {len(r['data'])}: overlaps found"
    return {**r, "answer": answer}


def value_help(words: list[str], prefix: str) -> dict:
    """Which values start with what the user typed? A trie answers by prefix."""
    trie = kernel().TrieState()
    for w in words:
        call("TRIE", "MUTATION", "INSERT", trie, word=w)
    r = call("TRIE", "SEARCH", "PREFIX", trie, prefix=prefix)
    answer = ", ".join(r["data"]) if r["data"] else f"Nothing starts with {prefix!r}"
    return {**r, "answer": answer}


# id -> the question, the area of the business, the governed call, and the function that answers it.
QUESTIONS = {
    "band": {"title": "Which rate band does a quantity fall in?", "area": "Pricing and charges",
             "op": ("SEQUENCE", "SEARCH", "LOWER_BOUND"), "fn": band_lookup},
    "order": {"title": "In which order can dependent charges be calculated?", "area": "Calculation",
              "op": ("GRAPH", "QUERY", "TOPOLOGICAL_SORT"), "fn": calculation_order},
    "scope": {"title": "Which organisation level covers two units?", "area": "Authorisation scope",
              "op": ("TREE", "QUERY", "LOWEST_COMMON_ANCESTOR"), "fn": shared_scope},
    "route": {"title": "What is the cheapest route between two locations?", "area": "Logistics",
              "op": ("GRAPH", "PATH", "DIJKSTRA"), "fn": cheapest_route},
    "urgent": {"title": "Which work items are due first?", "area": "Operations",
               "op": ("SEQUENCE", "QUERY", "TOP_K"), "fn": most_urgent},
    "dupes": {"title": "Which customer records describe the same party?", "area": "Master data",
              "op": ("UNION_FIND", "MUTATION", "GROUP_BY_KEYS"), "fn": duplicate_groups},
    "periods": {"title": "Do contract validity periods overlap?", "area": "Contracts",
                "op": ("SEQUENCE", "OPTIMIZATION", "MERGE_INTERVALS"), "fn": overlapping_periods},
    "prefix": {"title": "Which values start with what the user typed?", "area": "Value help",
               "op": ("TRIE", "SEARCH", "PREFIX"), "fn": value_help},
}


# ---------------------------------------------------------------------------- the catalogue
@lru_cache(maxsize=1)
def catalogue() -> list[dict]:
    """Every governed operation the kernel registers: structure, capability, operation and its descriptor."""
    registry = kernel().build_default_registry()
    rows = []
    for structure, capability, operation in registry.list_capabilities():
        d = registry.describe(structure, capability, operation)
        rows.append({"Structure": structure, "Capability": capability, "Operation": operation,
                     "Time": d.time_complexity, "Space": d.space_complexity,
                     "Changes state": "yes" if d.mutates_state else "no",
                     "Preconditions checked": "; ".join(d.preconditions) or "—"})
    return rows
