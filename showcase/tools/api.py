"""Compose a request to one of the four finance services from its published API contract. Nothing is sent."""
from __future__ import annotations

import json

from showcase import api_schema as api
from showcase.tools import html as h

BUCKETS = (("path", "Path", "path"), ("query", "Query", "query"), ("header", "Headers", "headers"))


def _starts() -> dict:
    out = {}
    for s in api.services():
        for e in api.examples(s["id"]):
            out[f'{s["id"]}.{e["id"]}'] = {"service": s["id"], "example": e["id"]}
        for n, _ in enumerate(api.operations(s["id"])):
            out[f'{s["id"]}.empty.{n}'] = {"service": s["id"]}
    return out


STARTS = _starts()


def _first(service: str, op: str) -> str:
    """Where a choice of operation leads: its first example, or an empty request."""
    return next((f'{service}.{e["id"]}' for e in api.examples(service) if e["operation"] == op), _empty(service, op))


def _empty(service: str, op: str) -> str:
    return f'{service}.empty.{[o["key"] for o in api.operations(service)].index(op)}'


def start(start_id: str) -> dict:
    service, _, example = start_id.partition(".")
    if example.startswith("empty."):
        op = api.operations(service)[int(example[6:])]["key"]
        request = {"path": {}, "query": {}, "headers": {}}
        schema = api.body_schema(service, op)
        if schema is not None:
            request["body"] = [] if schema.get("type") == "array" else {}
        example = None
    else:
        found = next(e for e in api.examples(service) if e["id"] == example)
        op, request = found["operation"], api.request_of(found)
    return {"start": start_id, "service": service, "op": op, "example": example, "request": request, "bad": None}


# ---------------------------------------------------------------------------- one field
def _scalar(node: dict) -> bool:
    node, _ = api.nullable(node)
    if "anyOf" in node:
        return all(o.get("type") in ("string", "number", "integer") for o in node["anyOf"])
    return node.get("type") in ("string", "number", "integer", "boolean")


def from_text(text: str, node: dict):
    """Text typed into a field, as JSON would carry it for this schema. What does not fit is kept, so it shows."""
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
    return text


def _hint(node: dict) -> str:
    node, nullable = api.nullable(node)
    facts = [f"{k} {node[k]}" for k in ("minLength", "maxLength", "minimum", "maximum", "pattern", "format") if k in node]
    if "x-digits" in node:
        facts.append(f"{node['x-digits']['integer']}.{node['x-digits']['fraction']} digits")
    if nullable:
        facts.append("may be null")
    return " ".join(b for b in (node.get("description", ""), "Schema: " + ", ".join(facts) if facts else "") if b)


def _field(key: str, label: str, node: dict, value, required: bool, edit: dict) -> tuple[str, object]:
    """The control, and the value the request now has for it."""
    plain, _ = api.nullable(node)
    title, hint = f"{label} *" if required else label, _hint(node)
    if "enum" in plain:
        choices = ([] if required else [""]) + list(plain["enum"])
        if key in edit:
            value = next((c for c in choices if str(c) == edit[key]), "")
        if value not in choices:
            value = choices[0]
        control = h.select(key, [(c, "(not set)" if c == "" else c) for c in choices], value)
        return h.wrap(key, title, control, hint), None if value == "" else value
    if plain.get("type") == "boolean":
        value = bool(edit.get(key, value))
        return h.switch(key, title, value, hint), value
    text = edit.get(key, "" if value is None else h.shown(value))
    hold = "YYYY-MM-DD" if plain.get("format") == "date" else str(plain.get("default", ""))
    return h.wrap(key, title, h.text(key, text, hold), hint), None if text == "" else from_text(text, node)


def _parameters(service: str, op: str, before: dict, edit: dict) -> tuple[str, dict]:
    html, out = [], {"path": {}, "query": {}, "headers": {}}
    params = api.parameters(service, op)
    if not params:
        html.append('<p class="sc-small">No parameters.</p>')
    for where, title, bucket in BUCKETS:
        mine = [p for p in params if p["in"] == where]
        if not mine:
            continue
        html.append(f"<h4>{title}</h4>")
        low = where == "header"
        given = {k.lower() if low else k: (k, v) for k, v in before.get(bucket, {}).items()}
        for p in mine:
            name, value = given.get(p["name"].lower() if low else p["name"], (p["name"], None))
            schema = api.resolve_schema(service, op, p.get("schema", {}))
            if p.get("description"):
                schema = {**schema, "description": p["description"]}
            control, chosen = _field(f'{where}|{p["name"]}', p["name"], schema, value, p.get("required", False), edit)
            html.append(control)
            if chosen not in (None, ""):
                out[bucket][name] = str(chosen) if low else chosen
        order = list(before.get(bucket, {}))           # the request's own order, then the document's
        out[bucket] = dict(sorted(out[bucket].items(), key=lambda kv: order.index(kv[0]) if kv[0] in order else len(order)))
    return "".join(html), out


def _ordered(names: list[str], value) -> list[str]:
    seen = list(value) if isinstance(value, dict) else (list(value[0]) if value and isinstance(value[0], dict) else [])
    return [n for n in seen if n in names] + [n for n in names if n not in seen]


def _table(state: dict, items: dict, value, edit: dict, action: str) -> tuple[str, list]:
    """A list of flat objects, one table row each. What was typed is kept beside the request, blank rows included."""
    service, op = state["service"], state["op"]
    if "rows" not in state:
        columns = _ordered(list(items["properties"]), value)
        state["columns"] = columns
        state["rows"] = [{c: "" if r.get(c) is None else str(r.get(c)) for c in columns}
                         for r in (value if isinstance(value, list) else [])]
    columns, lines = state["columns"], state["rows"]
    for key, text in edit.items():
        if key.startswith("rows|"):
            _, i, column = key.split("|", 2)
            lines[int(i)][column] = text
    if action == "rows-add":
        lines.append(dict.fromkeys(columns, ""))
    elif action.startswith("rows-remove|"):
        lines.pop(int(action.split("|")[1]))
    nodes = {c: api.resolve_schema(service, op, items["properties"][c]) for c in columns}
    out = []
    for line in lines:
        item = {}
        for c in columns:
            cell = line[c].strip()
            if cell:
                item[c] = from_text(cell, nodes[c])
            elif api.nullable(nodes[c])[1]:
                item[c] = None
        if any(v is not None for v in item.values()):
            out.append(item)
    about = (items.get("description", "") + " One row per item; an empty cell is left out, or null where the field may "
             "be null.").strip()
    hints = "".join(f"<li><code>{h.escape(c)}</code>: {h.rich(_hint(nodes[c]))}</li>" for c in columns if _hint(nodes[c]))
    html = (f'<p class="sc-small">{h.rich(about)}</p>'
            + h.rows("rows", [(c, f"{c} *" if c in items.get("required", []) else c) for c in columns], lines)
            + (h.fold("rows-about", "What each column takes", f"<ul>{hints}</ul>") if hints else ""))
    return html, out


def _body(state: dict, before: dict, edit: dict, action: str) -> tuple[str, object]:
    service, op, value = state["service"], state["op"], before.get("body")
    schema = api.body_schema(service, op)

    def flat(props) -> bool:
        return all(_scalar(api.resolve_schema(service, op, p)) for p in props.values())
    if schema.get("type") == "object" and schema.get("properties") and flat(schema["properties"]):
        given, html, out = value if isinstance(value, dict) else {}, [], {}
        if schema.get("description"):
            html.append(f'<p class="sc-small">{h.rich(schema["description"])}</p>')
        for name in _ordered(list(schema["properties"]), given):
            control, chosen = _field(f"body|{name}", name, api.resolve_schema(service, op, schema["properties"][name]),
                                     given.get(name), name in schema.get("required", []), edit)
            html.append(control)
            if chosen is not None:
                out[name] = chosen
        return "".join(html), out
    items = api.resolve_schema(service, op, schema.get("items", {})) if schema.get("type") == "array" else None
    if items and items.get("type") == "object" and flat(items.get("properties", {})):
        return _table(state, items, value, edit, action)
    error = ""
    if "json" in edit:
        try:
            value, state["bad"] = json.loads(edit["json"]) if edit["json"].strip() else None, None
        except json.JSONDecodeError as problem:
            state["bad"] = [edit["json"], f"The body is not valid JSON: {problem.msg} (line {problem.lineno}); the last "
                                          "valid value is kept."]
    text = json.dumps(value, indent=2) if value is not None else ""
    if state["bad"]:
        text, error = state["bad"]
    about = "Edited as JSON: " + (schema.get("description") or "this body has no fixed fields.")
    return h.wrap("json", "Body (JSON)", h.area("json", text, rows=10), about, error=error), value


# ---------------------------------------------------------------------------- the page
def _choose(state: dict) -> str:
    service, op, example = state["service"], state["op"], state["example"]
    svc = api.service(service)
    mine = [e for e in api.examples(service) if e["operation"] == op]
    here = f"{service}.{example}" if example else _empty(service, op)

    def title(o):
        return f'{o["key"]} · {o["op"].get("summary", "")}'.rstrip(" ·")
    return (
        h.starts("Service", [(f'{s["id"]}.{api.examples(s["id"])[0]["id"]}' if s["id"] != service else here, s["label"])
                             for s in api.services()], here)
        + f'<p class="sc-hint"><code>{svc["service"]}</code> · {h.escape(svc["stack"])}</p>'
        + h.starts("Operation", [(here if o["key"] == op else _first(service, o["key"]), title(o))
                                 for o in api.operations(service)], here)
        + h.starts("Example", [(f'{service}.{e["id"]}', e["title"]) for e in mine]
                   + [(_empty(service, op), "(empty request)")], here))


def show(state: dict, name: str | None = None, value=None) -> dict:
    service, op = state["service"], state["op"]
    edit = {name: value} if name and not name.startswith(("rows-add", "rows-remove")) else {}
    action = name if name and not edit else ""
    o = api.operation(service, op)
    example = next((e for e in api.examples(service) if e["id"] == state["example"]), None)
    about = example["summary"] if example else (o["op"].get("description") or "Start from an empty request.")
    form = [_choose(state), f'<p class="sc-small">{h.rich(about)}</p>']
    if o["document"] == "adaptive":
        form.append(h.message("info", h.rich(
            "This operation exists only with `GENAI_ADAPTIVE=true` (the conversation API, behind verified ingress); "
            "it comes from `openapi.adaptive.json`.")))
    if o["path"].startswith(("/internal", "/jobs", "/pubsub")):
        form.append(h.message("info", "An internal endpoint: the platform calls it (Cloud Scheduler, a Pub/Sub push), "
                                      "not a person."))
    if o["op"].get("description") and example:
        form.append(f'<p class="sc-small">{h.rich(o["op"]["description"])}</p>')
    before = state["request"]
    controls, request = _parameters(service, op, before, edit)
    form.append(h.box("Parameters", controls))
    if api.body_schema(service, op) is not None:
        controls, body = _body(state, before, edit, action)
        form.append(h.box("Body", controls))
        if body is not None:
            request["body"] = body
    form.append(h.bar(h.start("Reset to the example" if example else "Clear", state["start"])))
    state["request"] = request

    errors = api.validate(service, op, request)
    if errors:
        summary = f"{h.count(len(errors))}: the service would refuse this request (422 or 400)."
        out = [h.message("bad", summary), h.problems(f'<code>{h.escape(e["path"])}</code>: {h.rich(e["message"])}'
                                                     for e in errors)]
    else:
        summary = "Valid against the service's OpenAPI document."
        out = [h.message("good", summary)]
    lines = [f"{o['method'].upper()} {api.url(service, op, request, base='')}",
             *(f"{k}: {v}" for k, v in request.get("headers", {}).items())]
    if "body" in request:
        lines += ["", json.dumps(request["body"], indent=2)]
    out.append(h.code("Request", "\n".join(lines)))
    out.append(h.code("curl", api.curl(service, op, request) + "\n",
                      f'{service}-{state["example"] or "(empty request)"}.sh'))
    out.append('<p class="sc-small">' + h.rich(
        "Set `BASE_URL` to where the service runs (for example a local `uvicorn` or `mvn spring-boot:run`). "
        + api.examples_note(service)) + "</p>")
    return {"form": "".join(form), "out": "".join(out), "summary": summary}
