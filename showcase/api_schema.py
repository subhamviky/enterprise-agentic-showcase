"""The four finance services' published API contracts, read from pinned copies: no service code is imported.

data/api_builder/<service>/ holds byte-for-byte copies of each service's api/openapi.json (the
genai assistant also has openapi.adaptive.json, its surface with GENAI_ADAPTIVE=true) and
api/examples.json, at the commit in data/api_builder/source.json. Each repository's own contract
test proves the document is the service's (the app's own OpenAPI, or for the Java service its
handler mappings, DTOs and constraints) and that every example is accepted by its route.
tools/verify_request_schema.py compares the copies with the pinned commits.

validate() checks a request against the document: required parameters and their schemas, and
the body against the JSON Schema subset these documents use (type, anyOf, required, properties,
additionalProperties, items, enum, pattern, minLength, maxLength, minimum, maximum, format date /
uuid, and settlement's x-digits). Nothing is sent anywhere.
"""
from __future__ import annotations

import copy
import json
import re
import shlex
from datetime import date
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path
from typing import Any
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "api_builder"
METHODS = ("get", "post", "put", "patch", "delete")


@lru_cache(maxsize=1)
def source() -> dict:
    return json.loads((DATA / "source.json").read_text(encoding="utf-8"))


def services() -> list[dict]:
    return source()["services"]


def service(service_id: str) -> dict:
    return next(s for s in services() if s["id"] == service_id)


@lru_cache(maxsize=None)
def _read(service_id: str, name: str) -> dict:
    return json.loads((DATA / service_id / name).read_text(encoding="utf-8"))


def documents(service_id: str) -> dict[str, dict]:
    """{"default": document, "adaptive": document?}"""
    files = service(service_id)["files"]
    out = {"default": _read(service_id, "openapi.json")}
    if "openapi.adaptive.json" in files:
        out["adaptive"] = _read(service_id, "openapi.adaptive.json")
    return out


def examples(service_id: str) -> list[dict]:
    return copy.deepcopy(_read(service_id, "examples.json")["examples"])


def examples_note(service_id: str) -> str:
    return _read(service_id, "examples.json").get("note", "")


def operations(service_id: str) -> list[dict]:
    """Every documented operation (health excluded), with the document it is in."""
    docs = documents(service_id)
    seen, out = set(), []
    for variant, doc in docs.items():
        for path, ops in doc["paths"].items():
            for method, op in ops.items():
                key = f"{method.upper()} {path}"
                if method not in METHODS or key in seen or path == "/health":
                    continue
                seen.add(key)
                out.append({"key": key, "method": method, "path": path, "op": op, "document": variant})
    return out


def operation(service_id: str, key: str) -> dict:
    return next(o for o in operations(service_id) if o["key"] == key)


def deref(doc: dict, node: dict) -> dict:
    while isinstance(node, dict) and "$ref" in node:
        node = doc["components"]["schemas"][node["$ref"].split("/")[-1]]
    return node


def body_schema(service_id: str, key: str) -> dict | None:
    o = operation(service_id, key)
    schema = (o["op"].get("requestBody") or {}).get("content", {}).get("application/json", {}).get("schema")
    return deref(documents(service_id)[o["document"]], schema) if schema is not None else None


def parameters(service_id: str, key: str) -> list[dict]:
    o = operation(service_id, key)
    return o["op"].get("parameters", [])


def resolve_schema(service_id: str, key: str, node: dict) -> dict:
    return deref(documents(service_id)[operation(service_id, key)["document"]], node)


def nullable(node: dict) -> tuple[dict, bool]:
    """A pydantic Optional (anyOf [X, null]) as (X, True); anything else as (node, False)."""
    options = node.get("anyOf")
    if options and any(o.get("type") == "null" for o in options):
        rest = [o for o in options if o.get("type") != "null"]
        if len(rest) == 1:
            return {**{k: v for k, v in node.items() if k != "anyOf"}, **rest[0]}, True
    return node, False


# ---------------------------------------------------------------------------- validation
_TYPES = {"string": str, "boolean": bool, "object": dict, "array": list}


def _type_ok(value: Any, kind: str) -> bool:
    if kind == "null":
        return value is None
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, _TYPES[kind])


def check(value: Any, node: dict, path: str, doc: dict, errors: list) -> None:
    """Errors for value against a schema node, each {"path", "message"}."""
    node = deref(doc, node)
    if "anyOf" in node:
        trials = []
        for option in node["anyOf"]:
            found: list = []
            check(value, option, path, doc, found)
            if not found:
                return
            trials.append(found)
        errors.append({"path": path, "message": "matches none of: " + "; ".join(
            {t[0]["message"] for t in trials if t})})
        return
    kind = node.get("type")
    if kind and not _type_ok(value, kind):
        errors.append({"path": path, "message": f"must be {kind}"})
        return
    if "enum" in node and value not in node["enum"]:
        errors.append({"path": path, "message": f"one of {node['enum']}"})
    if isinstance(value, str):
        if len(value) < node.get("minLength", 0):
            errors.append({"path": path, "message": "required" if node.get("minLength") == 1
                           else f"at least {node['minLength']} characters"})
        if "maxLength" in node and len(value) > node["maxLength"]:
            errors.append({"path": path, "message": f"at most {node['maxLength']} characters"})
        if "pattern" in node and not re.search(node["pattern"], value):
            errors.append({"path": path, "message": f"must match {node['pattern']}"})
        fmt = node.get("format")
        try:
            if fmt == "date":
                date.fromisoformat(value)
            elif fmt == "uuid":
                UUID(value)
        except ValueError:
            errors.append({"path": path, "message": f"not a valid {fmt}"})
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in node and value < node["minimum"]:
            errors.append({"path": path, "message": f"at least {node['minimum']}"})
        if "maximum" in node and value > node["maximum"]:
            errors.append({"path": path, "message": f"at most {node['maximum']}"})
        digits = node.get("x-digits")
        if digits:
            try:
                d = Decimal(str(value)).normalize()
                exponent = d.as_tuple().exponent
                fraction = max(0, -exponent)
                integer = len(d.as_tuple().digits) - fraction
                if fraction > digits["fraction"] or integer > digits["integer"]:
                    errors.append({"path": path, "message": f"at most {digits['integer']} integer and "
                                                            f"{digits['fraction']} decimal digits"})
            except InvalidOperation:
                pass
    if isinstance(value, dict):
        props = node.get("properties", {})
        for name in node.get("required", []):
            if name not in value:
                errors.append({"path": f"{path}.{name}" if path else name, "message": "required"})
        for name, sub in value.items():
            where = f"{path}.{name}" if path else name
            if name in props:
                check(sub, props[name], where, doc, errors)
            elif node.get("additionalProperties") is False:
                errors.append({"path": where, "message": "not a field of this request"})
    if isinstance(value, list) and "items" in node:
        for i, item in enumerate(value):
            check(item, node["items"], f"{path}[{i}]", doc, errors)


def _coerce(value: Any, node: dict) -> Any:
    """A parameter typed in as text, as the server would read it (integers from query strings)."""
    if isinstance(value, str) and node.get("type") == "integer" and re.fullmatch(r"-?\d+", value.strip()):
        return int(value)
    return value


def validate(service_id: str, key: str, request: dict) -> list[dict]:
    """Problems with a request {path, query, headers, body?} for one operation."""
    o = operation(service_id, key)
    doc = documents(service_id)[o["document"]]
    errors: list[dict] = []
    given = {"path": request.get("path", {}), "query": request.get("query", {}),
             "header": {k.lower(): v for k, v in request.get("headers", {}).items()}}
    known = {"path": set(), "query": set(), "header": set()}
    for p in o["op"].get("parameters", []):
        where, name = p["in"], p["name"]
        lookup = name.lower() if where == "header" else name
        known[where].add(lookup)
        value = given[where].get(lookup)
        label = f"{where} {name}"
        if value in (None, ""):
            if p.get("required"):
                errors.append({"path": label, "message": "required"})
            continue
        check(_coerce(value, p.get("schema", {})), p.get("schema", {}), label, doc, errors)
    for where, values in given.items():
        for name in values:
            if name not in known[where]:
                errors.append({"path": f"{where} {name}", "message": "not a parameter of this operation"})
    body = (o["op"].get("requestBody") or {})
    schema = body.get("content", {}).get("application/json", {}).get("schema")
    if schema is None:
        if "body" in request:
            errors.append({"path": "body", "message": "this operation takes no body"})
    elif "body" not in request:
        if body.get("required"):
            errors.append({"path": "body", "message": "required"})
    else:
        check(request["body"], schema, "body", doc, errors)
    return errors


# ---------------------------------------------------------------------------- the request
def url(service_id: str, key: str, request: dict, base: str = "$BASE_URL") -> str:
    o = operation(service_id, key)
    path = o["path"]
    for name, value in request.get("path", {}).items():
        path = path.replace("{" + name + "}", str(value))
    query = "&".join(f"{k}={v}" for k, v in request.get("query", {}).items() if v not in (None, ""))
    return f"{base}{path}" + (f"?{query}" if query else "")


def curl(service_id: str, key: str, request: dict) -> str:
    """The curl command for the request. $BASE_URL stays a shell variable: set it to where the service runs."""
    o = operation(service_id, key)
    lines = [f'curl -X {o["method"].upper()} "{url(service_id, key, request)}"']
    for name, value in request.get("headers", {}).items():
        if value not in (None, ""):
            lines.append(f"-H {shlex.quote(f'{name}: {value}')}")
    if "body" in request:
        lines.append("-H 'Content-Type: application/json'")
        lines.append(f"-d {shlex.quote(json.dumps(request['body']))}")
    return " \\\n  ".join(lines)


def request_of(example: dict) -> dict:
    """An example as a request {path, query, headers, body?}."""
    out = {k: copy.deepcopy(example.get(k, {})) for k in ("path", "query", "headers")}
    if "body" in example:
        out["body"] = copy.deepcopy(example["body"])
    return out
