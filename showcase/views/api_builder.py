"""API request builder: compose a request to one of the four finance services, from its published API contract.

Nothing is sent. The operations, parameters, body fields and their checks come from each service's
api/openapi.json, and the presets from its api/examples.json, pinned copies in data/api_builder/
(see showcase/api_schema.py). The page shows the request, the problems the service would refuse,
and a curl command that uses $BASE_URL for wherever the service runs.
"""
from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from showcase import api_schema as api
from showcase.ui import header

NONE = "(empty request)"


# ---------------------------------------------------------------------------- state
def _load(service_id: str, key: str, example_id: str | None) -> None:
    st.session_state.ab_service = service_id
    st.session_state.ab_op = key
    st.session_state.ab_example = example_id
    if example_id:
        ex = next(e for e in api.examples(service_id) if e["id"] == example_id)
        st.session_state.ab_req = api.request_of(ex)
    else:
        st.session_state.ab_req = {"path": {}, "query": {}, "headers": {}}
        if api.body_schema(service_id, key) is not None:
            st.session_state.ab_req["body"] = [] if api.body_schema(service_id, key).get("type") == "array" else {}
    st.session_state.ab_gen = st.session_state.get("ab_gen", 0) + 1


def _first_example(service_id: str, key: str) -> str | None:
    return next((e["id"] for e in api.examples(service_id) if e["operation"] == key), None)


def _init() -> None:
    if "ab_service" in st.session_state:
        return
    ids = [s["id"] for s in api.services()]
    service_id = st.query_params.get("service") if st.query_params.get("service") in ids else ids[0]
    wanted = st.query_params.get("example")
    ex = next((e for e in api.examples(service_id) if e["id"] == wanted), api.examples(service_id)[0])
    _load(service_id, ex["operation"], ex["id"])


# ---------------------------------------------------------------------------- fields
def _scalar(node: dict) -> bool:
    node, _ = api.nullable(node)
    if "anyOf" in node:
        return all(o.get("type") in ("string", "number", "integer") for o in node["anyOf"])
    return node.get("type") in ("string", "number", "integer", "boolean")


def _from_text(text: str, node: dict):
    """Text typed into a field, as JSON would carry it for this schema."""
    node, _ = api.nullable(node)
    kinds = {o.get("type") for o in node.get("anyOf", [])} or {node.get("type")}
    if "string" in kinds:
        return text
    try:
        if "integer" in kinds and text.strip().lstrip("-").isdigit():
            return int(text)
        if kinds & {"number", "integer"}:
            return float(text) if any(c in text for c in ".eE") else int(text)
    except ValueError:
        pass
    return text                                    # kept, so the problem shows


def _help(node: dict, extra: str = "") -> str:
    node, nullable = api.nullable(node)
    bits = [node.get("description", "")]
    facts = [f"{k} {node[k]}" for k in ("minLength", "maxLength", "minimum", "maximum", "pattern", "format")
             if k in node]
    if "x-digits" in node:
        facts.append(f"{node['x-digits']['integer']}.{node['x-digits']['fraction']} digits")
    if nullable:
        facts.append("may be null")
    if facts:
        bits.append("Schema: " + ", ".join(map(str, facts)))
    if extra:
        bits.append(extra)
    return "\n\n".join(b for b in bits if b) or None


def _field(label: str, node: dict, value, key: str, required: bool):
    node_, _ = api.nullable(node)
    label = f"{label} *" if required else label
    if "enum" in node_:
        options = ([] if required else [None]) + list(node_["enum"])
        return st.selectbox(label, options, index=options.index(value) if value in options else 0, key=key,
                            help=_help(node), format_func=lambda v: "(not set)" if v is None else str(v))
    if node_.get("type") == "boolean":
        return st.toggle(label, value=bool(value), key=key, help=_help(node))
    shown = "" if value is None else (value if isinstance(value, str) else json.dumps(value))
    placeholder = "YYYY-MM-DD" if node_.get("format") == "date" else str(node_.get("default", ""))
    text = st.text_input(label, value=shown, key=key, help=_help(node), placeholder=placeholder)
    return None if text == "" else _from_text(text, node)


def _parameters(service_id: str, key: str, request: dict, gen: int) -> dict:
    out = {"path": {}, "query": {}, "headers": {}}
    params = api.parameters(service_id, key)
    if not params:
        st.caption("No parameters.")
    for where, title in (("path", "Path"), ("query", "Query"), ("header", "Headers")):
        mine = [p for p in params if p["in"] == where]
        if not mine:
            continue
        st.markdown(f"*{title}*")
        bucket = "headers" if where == "header" else where
        given = {k.lower() if where == "header" else k: (k, v) for k, v in request.get(bucket, {}).items()}
        for p in mine:
            lookup = p["name"].lower() if where == "header" else p["name"]
            name, value = given.get(lookup, (p["name"], None))
            schema = api.resolve_schema(service_id, key, p.get("schema", {}))
            if p.get("description"):
                schema = {**schema, "description": p["description"]}
            chosen = _field(p["name"], schema, value, f"ab{gen}:{where}:{p['name']}", p.get("required", False))
            if chosen not in (None, ""):
                out[bucket][name] = str(chosen) if where == "header" else chosen
    for bucket, values in out.items():                 # keep the request's own order, then the document's
        order = list(request.get(bucket, {}))
        out[bucket] = dict(sorted(values.items(), key=lambda kv: order.index(kv[0]) if kv[0] in order else len(order)))
    return out


def _ordered(names: list[str], value) -> list[str]:
    """Field names in the order the request already has them, then the schema's."""
    seen = list(value) if isinstance(value, dict) else (list(value[0]) if value and isinstance(value[0], dict) else [])
    return [n for n in seen if n in names] + [n for n in names if n not in seen]


def _object_fields(service_id: str, key: str, schema: dict, value: dict, gen: int, prefix: str) -> dict:
    out = {}
    required = set(schema.get("required", []))
    for name in _ordered(list(schema.get("properties", {})), value):
        prop = api.resolve_schema(service_id, key, schema["properties"][name])
        chosen = _field(name, prop, value.get(name), f"ab{gen}:{prefix}{name}", name in required)
        if chosen is not None:
            out[name] = chosen
    return out


def _body(service_id: str, key: str, request: dict, gen: int):
    schema = api.body_schema(service_id, key)
    value = request.get("body")
    items = api.resolve_schema(service_id, key, schema.get("items", {})) if schema.get("type") == "array" else None
    if schema.get("type") == "object" and schema.get("properties") and all(
            _scalar(api.resolve_schema(service_id, key, p)) for p in schema["properties"].values()):
        if schema.get("description"):
            st.caption(schema["description"])
        return _object_fields(service_id, key, schema, value if isinstance(value, dict) else {}, gen, "body.")
    if items and items.get("type") == "object" and all(
            _scalar(api.resolve_schema(service_id, key, p)) for p in items.get("properties", {}).values()):
        columns = _ordered(list(items["properties"]), value)
        st.caption((items.get("description", "") + " One row per item; an empty cell is left out, or null where the "
                    "field may be null.").strip())
        rows = [{c: ("" if r.get(c) is None else str(r.get(c))) for c in columns}
                for r in (value if isinstance(value, list) else [])]
        frame = pd.DataFrame(rows, columns=columns).astype(str)
        edited = st.data_editor(frame, num_rows="dynamic", use_container_width=True, key=f"ab{gen}:body:rows",
                                column_config={c: st.column_config.TextColumn(
                                    f"{c} *" if c in items.get("required", []) else c,
                                    help=_help(api.resolve_schema(service_id, key, items["properties"][c])))
                                    for c in columns})
        out = []
        for _, row in edited.iterrows():
            item = {}
            for c in columns:
                node = api.resolve_schema(service_id, key, items["properties"][c])
                cell = str(row[c]).strip()
                if cell not in ("", "nan", "None"):
                    item[c] = _from_text(cell, node)
                elif api.nullable(node)[1]:
                    item[c] = None
            if any(v is not None for v in item.values()):
                out.append(item)
        return out
    st.caption("Edited as JSON: " + (schema.get("description") or "this body has no fixed fields."))
    text = st.text_area("Body (JSON)", value=json.dumps(value, indent=2) if value is not None else "",
                        key=f"ab{gen}:body:json", height=200)
    try:
        return json.loads(text) if text.strip() else None
    except json.JSONDecodeError as error:
        st.error(f"The body is not valid JSON: {error.msg} (line {error.lineno}); the last valid value is kept.")
        return value


# ---------------------------------------------------------------------------- page
header("API request builder", "explore",
       intro="Compose a request to one of the four finance services: order to cash, reconciliation, settlement and the "
             "GenAI assistant. The operations, parameters, body fields and their checks come from each service's "
             "published OpenAPI document, and the presets from its synthetic examples. Nothing is sent: you get the "
             "request, what the service would refuse, and a curl command.")
st.caption("Each service's own contract test proves its document is the service's and that every example is accepted "
           "by its route. Pins: " + " · ".join(
               f"{s['label']} [{s['commit'][:7]}](https://github.com/{s['repo']}/tree/{s['commit']}/{s['service']}/api)"
               for s in api.services()) + ".")
_init()

services = api.services()
ids = [s["id"] for s in services]
gen = st.session_state.ab_gen
pick1, pick2 = st.columns([1, 2])
service_id = pick1.radio("Service", ids, index=ids.index(st.session_state.ab_service), key=f"ab_svc{gen}",
                         format_func=lambda i: api.service(i)["label"])
if service_id != st.session_state.ab_service:
    first = api.examples(service_id)[0]
    _load(service_id, first["operation"], first["id"])
    st.rerun()
svc = api.service(service_id)
pick1.caption(f"`{svc['service']}` · {svc['stack']}")

ops = api.operations(service_id)
keys = [o["key"] for o in ops]
key = pick2.selectbox("Operation", keys, index=keys.index(st.session_state.ab_op), key=f"ab_op{gen}",
                      format_func=lambda k: f"{k} · {api.operation(service_id, k)['op'].get('summary', '')}".rstrip(" ·"))
if key != st.session_state.ab_op:
    _load(service_id, key, _first_example(service_id, key))
    st.rerun()
mine = [e for e in api.examples(service_id) if e["operation"] == key]
choices = [e["id"] for e in mine] + [NONE]
current = st.session_state.ab_example or NONE
example_id = pick2.selectbox("Example", choices, index=choices.index(current) if current in choices else 0,
                             key=f"ab_ex{gen}",
                             format_func=lambda i: i if i == NONE else next(e["title"] for e in mine if e["id"] == i))
if example_id != current:
    _load(service_id, key, None if example_id == NONE else example_id)
    st.rerun()

o = api.operation(service_id, key)
example = next((e for e in mine if e["id"] == example_id), None)
pick2.caption(example["summary"] if example else (o["op"].get("description") or "Start from an empty request."))
if o["document"] == "adaptive":
    st.info("This operation exists only with `GENAI_ADAPTIVE=true` (the conversation API, behind verified ingress); "
            "it comes from `openapi.adaptive.json`.")
if o["path"].startswith(("/internal", "/jobs", "/pubsub")):
    st.info("An internal endpoint: the platform calls it (Cloud Scheduler, a Pub/Sub push), not a person.")

form_col, out_col = st.columns([3, 2], gap="large")
request_in = st.session_state.ab_req
with form_col:
    if o["op"].get("description") and example:
        st.caption(o["op"]["description"])
    with st.container(border=True):
        st.markdown("**Parameters**")
        request = _parameters(service_id, key, request_in, gen)
    if api.body_schema(service_id, key) is not None:
        with st.container(border=True):
            st.markdown("**Body**")
            body = _body(service_id, key, request_in, gen)
            if body is not None:
                request["body"] = body
    if st.button("Reset to the example" if example else "Clear", icon=":material/restart_alt:", key="ab_reset"):
        _load(service_id, key, example_id if example else None)
        st.rerun()

st.session_state.ab_req = request
errors = api.validate(service_id, key, request)

with out_col:
    if errors:
        st.error(f"{len(errors)} problem{'s' if len(errors) > 1 else ''}: the service would refuse this request "
                 "(422 or 400).")
        for e in errors:
            st.markdown(f"- `{e['path']}`: {e['message']}")
    else:
        st.success("Valid against the service's OpenAPI document.")
    st.markdown("**Request**")
    st.code(f"{o['method'].upper()} {api.url(service_id, key, request, base='')}", language="http", wrap_lines=True)
    if request.get("headers"):
        st.code("\n".join(f"{k}: {v}" for k, v in request["headers"].items()), language="http", wrap_lines=True)
    if "body" in request:
        st.code(json.dumps(request["body"], indent=2), language="json", wrap_lines=True)
    st.markdown("**curl**")
    command = api.curl(service_id, key, request)
    st.code(command, language="bash", wrap_lines=True)
    st.caption("Set `BASE_URL` to where the service runs (for example a local `uvicorn` or `mvn spring-boot:run`). "
               + api.examples_note(service_id))
    st.download_button("Download the curl command", command + "\n", file_name=f"{service_id}-{example_id}.sh",
                       mime="text/x-shellscript", icon=":material/download:", key="ab_download")
