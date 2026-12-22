"""E2A's configuration schema, read from a copy: no framework code is imported.

data/config_builder/e2a-config.schema.json is a byte-for-byte copy of e2a-framework's
schema/e2a-config.schema.json at the commit in source.json. tests/test_config_builder.py
checks the hash, and that this reader agrees with the document's own facts: every preset
passes, and every refusal rule's example is caught, naming that rule (E2A's
tests/test_config_schema.py proves the same facts against E2A's code).

The checks are ported from e2a.config_schema.check_profile / check_config.
"""
from __future__ import annotations

import copy
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "config_builder"


@lru_cache(maxsize=1)
def document() -> dict:
    return json.loads((DATA / "e2a-config.schema.json").read_text(encoding="utf-8"))


def source() -> dict:
    return json.loads((DATA / "source.json").read_text(encoding="utf-8"))


def keys() -> dict[str, dict]:
    return {k["key"]: k for k in document()["keys"]}


def rules() -> dict[str, dict]:
    return {r["id"]: r for r in document()["rules"]}


def presets() -> list[dict]:
    return document()["presets"]


def preset(preset_id: str) -> dict:
    return copy.deepcopy(next(p for p in presets() if p["id"] == preset_id))


def is_placeholder(value: Any) -> bool:
    return isinstance(value, str) and re.match(document()["profile"]["placeholder_pattern"], value.strip()) is not None


def type_ok(kind: str, value: Any) -> bool:
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    return isinstance(value, {"string": str, "boolean": bool, "array": list, "object": dict}[kind])


def _problem(path, rule, message):
    return {"path": path, "rule": rule, "kind": rules()[rule]["kind"], "message": message}


def _config_problems(config: dict, where: str, placeholders: bool, unknown_rule: str) -> list[dict]:
    out = []
    info = keys()
    prefix = config.get("io_config_prefix", info["io_config_prefix"]["default"])
    for key, value in config.items():
        path = f"{where}.{key}" if where else key
        if key not in info:
            if not key.startswith(prefix):
                out.append(_problem(path, unknown_rule, "not a registered config key"
                                    + (": E2A ignores it" if unknown_rule == "profile.unknown_config_key" else "")))
            continue
        if info[key].get("object"):
            if value is not None:
                out.append(_problem(path, "config.object", "an object: bind it in profile.bindings or set it in code"))
            continue
        if value is None or (placeholders and is_placeholder(value)):
            continue
        if not type_ok(info[key]["type"], value):
            out.append(_problem(path, "config.type", f"expects {info[key]['type']}"))
    return out


def check_profile(profile: dict) -> list[dict]:
    spec = document()["profile"]
    out = []
    for f in ("name",) + (() if profile.get("extends") else ("provider",)):
        if not profile.get(f):
            out.append(_problem(f, "profile.required", "required" + (
                " (or extend a profile, which supplies it)" if f == "provider" else "")))
    for f in sorted(set(profile) - set(spec["fields"])):
        out.append(_problem(f, "profile.unknown_field", "not a profile field"))
    if profile.get("extends") and profile["extends"] not in spec["shipped"]:
        out.append(_problem("extends", "profile.extends", f"no profile named {profile['extends']!r} ships with E2A"))
    for seam, target in (profile.get("bindings") or {}).items():
        if seam not in spec["seams"]:
            out.append(_problem(f"bindings.{seam}", "profile.unknown_seam", "not a seam"))
        elif not (isinstance(target, str) and re.match(spec["binding_pattern"], target)):
            out.append(_problem(f"bindings.{seam}", "profile.binding_format", "expects package.module:ClassName"))
    config = profile.get("config") or {}
    out += _config_problems(config, "config", True, "profile.unknown_config_key")
    for key, value in config.items():
        if keys().get(key, {}).get("secret") and value not in (None, "") and not is_placeholder(value):
            out.append(_problem(f"config.{key}", "profile.literal_secret", "a secret: use a ${VAR} placeholder"))
    return out


def check_config(config: dict) -> list[dict]:
    scopes = document()["scopes"]
    out = _config_problems({k: v for k, v in config.items() if k != "scopes"}, "", False, "config.unknown_key")
    for label, overlay in (config.get("scopes") or {}).items():
        path = f"scopes.{label}"
        if not re.match(scopes["label_pattern"], str(label)):
            out.append(_problem(path, "scopes.label", 'expects "tenant:<id>" or "agent:<name>"'))
        for key in sorted(overlay or {}):
            if key in scopes["unscopable"]:
                out.append(_problem(f"{path}.{key}", "scopes.unscopable", "a scope may not set this key"))
            elif key not in keys():
                out.append(_problem(f"{path}.{key}", "scopes.unknown_key", "not a registered config key"))
        out += _config_problems({k: v for k, v in (overlay or {}).items() if k in keys()}, path, False,
                                "config.unknown_key")
    return out


def check(kind: str, data: dict) -> list[dict]:
    return check_profile(data) if kind == "profile" else check_config(data)


def apply_example(data: dict, example: dict) -> dict:
    """A rule's example applied to its preset's data (as e2a.config_schema.apply_example)."""
    data = copy.deepcopy(data)
    for path, value in example.get("set", {}).items():
        head, _, rest = path.partition(".")
        if not rest:
            data[head] = value
            continue
        node = data.setdefault(head, {})
        if head == "scopes":
            label, _, key = rest.partition(".")
            if key:
                node.setdefault(label, {})[key] = value
            else:
                node[label] = value
        else:
            node[rest] = value
    for path in example.get("unset", []):
        data.pop(path, None)
    return data


def env_lines(config: dict) -> list[str]:
    """The settings that have an environment variable, as .env lines (objects and scopes are left out)."""
    out = []
    for key, value in config.items():
        spec = keys().get(key)
        if not spec or not spec.get("env") or spec.get("object") or value is None:
            continue
        text = json.dumps(value) if isinstance(value, (list, dict)) else (
            str(value).lower() if isinstance(value, bool) else str(value))
        out.append(f"{spec['env']}={'' if spec.get('secret') and not is_placeholder(value) else text}"
                   + ("   # secret: set it in your secret store" if spec.get("secret") else ""))
    return out
