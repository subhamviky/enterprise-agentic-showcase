"""The A2C request schema, read from a copy: no framework code is imported.

data/request_builder/a2c-request.schema.json is a byte-for-byte copy of a2c-framework's
schema/a2c-request.schema.json at the commit in source.json. tests/test_request_builder.py
checks the hash, and that this reader agrees with the document's own facts: every scenario
is valid, and every error rule's example is refused, naming that rule (A2C's
smoke_test_request_schema proves the same facts against A2C's code).
tools/verify_request_schema.py compares the copy with the pinned commit.

This is a reader for the subset the document uses, ported from a2c_request_schema.validate.
"""
from __future__ import annotations

import copy
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "request_builder"
MISSING = object()


@lru_cache(maxsize=1)
def document() -> dict:
    return json.loads((DATA / "a2c-request.schema.json").read_text(encoding="utf-8"))


def source() -> dict:
    return json.loads((DATA / "source.json").read_text(encoding="utf-8"))


def defs() -> dict:
    return document()["$defs"]


def entries() -> dict:
    return document()["entries"]


def rules() -> list[dict]:
    return document()["x-rules"]


def scenarios() -> list[dict]:
    return document()["x-scenarios"]


def scenario(scenario_id: str) -> dict:
    for s in scenarios():
        if s["id"] == scenario_id:
            return copy.deepcopy(s)
    raise KeyError(scenario_id)


def deref(node: dict) -> dict:
    """A property node, with a $ref replaced by its def (the property's own title wins)."""
    if "$ref" in node:
        target = defs()[node["$ref"].split("/")[-1]]
        return {**target, **{k: v for k, v in node.items() if k != "$ref"}}
    return node


def always_added_nfrs() -> list[str]:
    """The NFRs A2C adds to every service (stated in the a2c_sdlc schema)."""
    text = defs()["a2c_sdlc"]["properties"]["mandatory_nfrs"].get("description", "")
    match = re.match(r"A2C always adds (.+)$", text)
    return [n.strip() for n in match.group(1).split(",")] if match else []


# ---------------------------------------------------------------------------- paths
def _tokens(path: str) -> list[str]:
    return [t for t in re.split(r"\.(?![^\[]*\])", path) if t] if path else []


def resolve(data: Any, path: str) -> list[Any]:
    """Every value at path: "a.b", "list[*].name" (each item), "map.*" (each value), "list.0"."""
    values = [data]
    for tok in _tokens(path):
        nxt = []
        each = tok.endswith("[*]")
        key = tok[:-3] if each else tok
        for v in values:
            if key == "*":
                nxt += list(v.values()) if isinstance(v, dict) else []
                continue
            if isinstance(v, dict) and key in v:
                v = v[key]
            elif isinstance(v, list) and key.isdigit() and int(key) < len(v):
                v = v[int(key)]
            else:
                continue
            if each:
                nxt += v if isinstance(v, list) else []
            else:
                nxt.append(v)
        values = nxt
    return values


def get(data: Any, path: str, default: Any = MISSING) -> Any:
    found = resolve(data, path)
    return found[0] if found else default


def put(data: dict, path: str, value: Any) -> None:
    """Set a dotted path, creating objects on the way; MISSING removes the key (and empty parents)."""
    keys = path.split(".")
    trail = [data]
    node = data
    for key in keys[:-1]:
        if value is MISSING and not isinstance(node.get(key), dict):
            return
        node = node.setdefault(key, {})
        trail.append(node)
    if value is MISSING:
        node.pop(keys[-1], None)
        for parent, key, child in reversed(list(zip(trail[:-1], keys[:-1], trail[1:]))):
            if child == {}:
                parent.pop(key, None)
    else:
        node[keys[-1]] = value


def present(v: Any) -> bool:
    return v is not MISSING and v is not None and v != "" and v != [] and v != {}


# ---------------------------------------------------------------------------- rules
def _holds(cond: dict, data: Any) -> bool:
    v = get(data, cond["path"], cond.get("default", MISSING))
    if "present" in cond:
        return present(v) == cond["present"]
    if "eq" in cond:
        return v == cond["eq"]
    if "ne" in cond:
        return v != cond["ne"]
    if "in" in cond:
        return v in cond["in"]
    raise ValueError(f"unknown condition {cond}")


def _broken(effect: dict, data: Any) -> str | None:
    if "require" in effect:
        return None if present(get(data, effect["require"])) else effect["require"]
    if "require_any" in effect:
        return None if any(present(get(data, p)) for p in effect["require_any"]) else "|".join(effect["require_any"])
    if "forbid" in effect:
        return effect["forbid"] if present(get(data, effect["forbid"])) else None
    if "not" in effect:
        return effect["not"] if get(data, effect["not"]) == effect["value"] else None
    if "in" in effect:
        v = get(data, effect["in"], effect.get("default", MISSING))
        return effect["in"] if v is not MISSING and v not in effect["values"] else None
    if "subset" in effect:
        v = get(data, effect["subset"])
        return effect["subset"] if isinstance(v, list) and set(v) - set(effect["values"]) else None
    if "unique" in effect:
        v = resolve(data, effect["unique"])
        return effect["unique"] if len(v) != len(set(map(str, v))) else None
    if "within" in effect:
        known = set(map(str, resolve(data, effect["of"])))
        return effect["within"] if any(str(v) not in known for v in resolve(data, effect["within"])) else None
    return None


def _instances(node: Any, schema_node: dict, path: str, out: list) -> list:
    if "$ref" in schema_node:
        name = schema_node["$ref"].split("/")[-1]
        out.append((name, path, node))
        return _instances(node, defs()[name], path, out)
    if isinstance(node, dict) and schema_node.get("type") == "object":
        for key, sub in (schema_node.get("properties") or {}).items():
            if key in node:
                _instances(node[key], sub, f"{path}.{key}" if path else key, out)
    if isinstance(node, list) and schema_node.get("type") == "array":
        for i, item in enumerate(node):
            _instances(item, schema_node.get("items", {}), f"{path}.{i}", out)
    return out


_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "integer": int, "number": (int, float)}


def _structure(node, schema_node, path, errors, extra_required=()):
    if "$ref" in schema_node:
        return _structure(node, defs()[schema_node["$ref"].split("/")[-1]], path, errors, extra_required)
    where = path or "(request)"
    expected = schema_node.get("type")
    if expected:
        ok = isinstance(node, _TYPES[expected]) and not (expected in ("integer", "number") and isinstance(node, bool))
        if not ok:
            errors.append({"path": where, "rule": "type", "message": f"must be {expected}"})
            return
    if "enum" in schema_node and node not in schema_node["enum"]:
        errors.append({"path": where, "rule": "enum", "message": f"one of {schema_node['enum']}"})
    if "pattern" in schema_node and isinstance(node, str) and not re.search(schema_node["pattern"], node):
        errors.append({"path": where, "rule": "pattern", "message": f"must match {schema_node['pattern']}"})
    for key, test in (("minimum", lambda v, m: v >= m), ("maximum", lambda v, m: v <= m),
                      ("exclusiveMinimum", lambda v, m: v > m)):
        if key in schema_node and isinstance(node, (int, float)) and not test(node, schema_node[key]):
            errors.append({"path": where, "rule": key, "message": f"{key} {schema_node[key]}"})
    if isinstance(node, dict) and expected == "object" and not schema_node.get("x-free"):
        props = schema_node.get("properties") or {}
        for key in list(schema_node.get("required", [])) + list(extra_required):
            if not present(node.get(key, MISSING)):
                errors.append({"path": f"{path}.{key}" if path else key, "rule": "required", "message": "required"})
        for key, value in node.items():
            sub = f"{path}.{key}" if path else key
            if key in props:
                _structure(value, props[key], sub, errors)
            elif schema_node.get("additionalProperties") is False:
                errors.append({"path": sub, "rule": "unknown", "message": "not a field of this request"})
    if isinstance(node, list) and expected == "array":
        if len(node) < schema_node.get("minItems", 0):
            errors.append({"path": where, "rule": "minItems", "message": f"at least {schema_node['minItems']}"})
        for i, item in enumerate(node):
            _structure(item, schema_node.get("items", {}), f"{path}.{i}", errors)


def _scopes(rule: dict) -> list[str]:
    return rule["scope"] if isinstance(rule["scope"], list) else [rule["scope"]]


def validate(request: dict, entry: str) -> list[dict]:
    """Errors for a request at one entry point, each with path, rule, message (and enforced_by)."""
    spec = entries()[entry]
    root = {"$ref": f"#/$defs/{spec['def']}"}
    errors: list[dict] = []
    _structure(request, root, "", errors, spec.get("required", ()))
    for name, path, value in _instances(request, root, "", []):
        for rule in rules():
            if rule["kind"] != "error" or name not in _scopes(rule) or not isinstance(value, dict):
                continue
            if all(_holds(c, value) for c in rule["when"]):
                for effect in rule["then"]:
                    bad = _broken(effect, value)
                    if bad:
                        errors.append({"path": f"{path}.{bad}" if path else bad, "rule": rule["id"],
                                       "message": rule["message"], "enforced_by": rule.get("enforced_by", "")})
    return errors


def ui_effects(request: dict, entry: str) -> list[dict]:
    """The effects that apply now, with absolute paths in "target" (hide, options, derive, require...)."""
    spec = entries()[entry]
    out = []
    for name, path, value in _instances(request, {"$ref": f"#/$defs/{spec['def']}"}, "", []):
        for rule in rules():
            if name in _scopes(rule) and isinstance(value, dict) and all(_holds(c, value) for c in rule["when"]):
                for effect in rule["then"]:
                    kind = next(k for k in ("hide", "options", "derive", "require", "require_any", "forbid", "in",
                                            "subset", "unique", "within", "not") if k in effect)
                    target = effect[kind]
                    if isinstance(target, str):
                        target = f"{path}.{target}" if path else target
                    out.append({"rule": rule["id"], "kind": kind, "target": target, "effect": effect,
                                "base": path, "rule_kind": rule["kind"]})
    return out


def derive(request: dict, entry: str) -> tuple[dict, dict[str, str]]:
    """The request with derived fields filled in, and {path: what it is derived from}."""
    request = copy.deepcopy(request)
    locked: dict[str, str] = {}
    for e in ui_effects(request, entry):
        if e["kind"] != "derive":
            continue
        effect = e["effect"]
        if "value" in effect:
            put(request, e["target"], effect["value"])
            locked[e["target"]] = f"always {effect['value']!r} ({e['rule']})"
        else:
            src = f"{e['base']}.{effect['from']}" if e["base"] else effect["from"]
            value = get(request, src)
            if present(value):
                put(request, e["target"], value)
                locked[e["target"]] = f"from {src}"
    return request, locked


def apply_example(request: dict, example: dict) -> dict:
    """An error rule's example: the scenario request with its set / unset / append applied."""
    request = copy.deepcopy(request)

    def parent(path):
        *head, last = path.split(".")
        node = request
        for key in head:
            node = node[int(key)] if isinstance(node, list) else node.setdefault(key, {})
        return node, last
    for path, value in example.get("set", {}).items():
        node, last = parent(path)
        if isinstance(node, list):
            node[int(last)] = value
        else:
            node[last] = value
    for path in example.get("unset", []):
        node, last = parent(path)
        node.pop(last, None)
    for path, value in example.get("append", {}).items():
        node, last = parent(path)
        node[last].append(value)
    return request
