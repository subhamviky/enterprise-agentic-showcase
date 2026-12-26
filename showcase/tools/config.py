"""Compose an E2A profile, or the config dict a service passes, from E2A's configuration schema. Nothing runs."""
from __future__ import annotations

import copy
import json
import re

from showcase import config_schema as cs
from showcase.tools import html as h

EMPTY = {"empty-profile": {"id": "empty-profile", "applies_to": "profile", "title": "An empty profile",
                           "summary": "Start from nothing: a name, and a provider or a profile to extend.",
                           "data": {"name": "my-profile", "extends": "simulated"}},
         "empty-config": {"id": "empty-config", "applies_to": "config", "title": "An empty config dict",
                          "summary": "Start from nothing: the settings a service passes as its config dict.",
                          "data": {}}}
KINDS = {"profile": "Profile (a file E2A loads by name)", "config": "Config dict (passed in code)"}
PRESETS = {**{p["id"]: p for p in cs.presets()}, **EMPTY}
BREAKABLE = [r for r in cs.document()["rules"] if r["kind"] == "error" and "example" in r]
STARTS = {**{p: {"preset": p} for p in PRESETS},
          **{f"rule.{r['id']}": {"preset": r["example"]["preset"]} for r in BREAKABLE}}
ALL = "All groups"


def start(start_id: str) -> dict:
    note = None
    if start_id.startswith("rule."):
        rule = next(r for r in BREAKABLE if r["id"] == start_id[5:])
        preset = PRESETS[rule["example"]["preset"]]
        data = cs.apply_example(preset["data"], rule["example"])
        note = f"Loaded **{preset['title']}**, changed to break rule `{rule['id']}`."
    else:
        preset, data = PRESETS[start_id], copy.deepcopy(PRESETS[start_id]["data"])
    state = {"preset": preset["id"], "kind": preset["applies_to"], "data": data, "note": note, "draft": {}, "scope": {}}
    if state["kind"] == "profile":
        state["rows"] = [{"seam": s, "class": c} for s, c in (data.get("bindings") or {}).items()]
    return state


# ---------------------------------------------------------------------------- the settings editor
def _read(spec: dict, text, env: bool):
    """(value, what is wrong) for what was typed; None when there is nothing valid to set."""
    kind = spec["type"]
    if env:
        return (text.strip(), "") if cs.is_placeholder(text) else (None, "Write it as ${VAR} or ${VAR:-default}.")
    if kind == "boolean":
        return bool(text), ""
    if text == "":
        return None, ""
    try:
        if kind == "integer":
            return int(text), ""
        if kind == "number":
            return float(text), ""
        if kind in ("array", "object"):
            return json.loads(text), ""
    except json.JSONDecodeError as error:
        return None, f"Not valid JSON: {error.msg}"
    except ValueError:
        return None, "Not a whole number." if kind == "integer" else "Not a number."
    return text, ""


def _first_text(spec: dict, env: bool):
    default = spec.get("default")
    if env:
        return f"${{{spec['env']}}}"
    if spec["type"] == "boolean":
        return bool(default)
    if spec["type"] in ("array", "object"):
        return json.dumps(default if default is not None else ([] if spec["type"] == "array" else {}))
    return "" if default is None else str(default)


def _settings(state: dict, settings: dict, where: str, placeholders: bool, exclude: tuple, name: str, value) -> str:
    """The settings in `settings` (changed in place) and the registered keys to add. Its edits are named where|..."""
    keys = cs.keys()
    act = name[len(where) + 1:] if name.startswith(where + "|") else ""
    if act.startswith("remove|"):
        settings.pop(act[7:], None)
    draft = state["draft"].setdefault(where, {"group": ALL, "key": None})
    if act == "group":
        draft.update(group=value, key=None)
    elif act == "key":
        draft["key"] = value
    choices = [k for k, s in keys.items() if k not in exclude and draft["group"] in (ALL, s["group"])]
    if draft["key"] not in choices:
        draft["key"] = choices[0]
    key = draft["key"]
    spec = keys[key]
    can_env = placeholders and bool(spec.get("env"))
    if act in ("group", "key") or "text" not in draft:
        draft["env"] = can_env and bool(spec.get("secret"))
        draft["text"] = _first_text(spec, draft["env"])
    elif act == "env":
        draft["env"] = bool(value)
        draft["text"] = _first_text(spec, draft["env"])
    elif act == "text":
        draft["text"] = value
    ready, wrong = (None, "") if spec.get("object") else _read(spec, draft["text"], draft["env"])
    if act == "set" and ready is not None:
        settings[key] = ready

    html, shown = [], [k for k in settings if k not in exclude]
    if shown:
        lines = "".join(
            f'<li data-id="{h.escape(k)}"><span><code>{h.escape(k)}</code> = <code>{h.escape(h.shown(settings[k]))}</code> '
            f'<small>{keys.get(k, {}).get("type", "?")} · env {h.escape(keys.get(k, {}).get("env") or "—")}</small></span>'
            f'{h.button("Remove", f"{where}|remove|{k}", about=f"Remove {k}")}</li>' for k in shown)
        html.append(f'<ul class="sc-set">{lines}</ul>')
    else:
        html.append('<p class="sc-small">No settings yet: every key keeps its default.</p>')

    default = spec.get("default_text") or ("(unset)" if spec.get("default") is None else h.shown(spec["default"]))
    scoped = "; ".join(f"{v} for {c}" for c, v in (spec.get("scoped_defaults") or {}).items())

    def label(k):
        return k + (" 🔑" if keys[k].get("secret") else "") + (" ⛓" if keys[k].get("object") else "")
    add = [h.wrap(f"{where}|group", "Group", h.select(f"{where}|group", [(g, g) for g in (ALL, *cs.document()["groups"])],
                                                      draft["group"])),
           h.wrap(f"{where}|key", f"Key ({len(choices)})", h.select(f"{where}|key", [(k, label(k)) for k in choices], key)),
           '<p class="sc-hint">' + h.rich(
               f"**{spec['type']}** · default `{default}`{f' ({scoped})' if scoped else ''} · env `{spec.get('env') or 'none'}`"
               f" · {spec['group']} · registered by {spec['registered_by']}. Read by: {spec['used_by']}") + "</p>"]
    if spec.get("object"):
        seam = key in cs.document()["profile"]["seams"]
        add.append(h.message("info", "An object, not a value: " + (
            "bind it in the profile's Bindings." if seam else "the service sets it in code.")))
    else:
        if can_env:
            add.append(h.switch(f"{where}|env", "Read it from an environment variable (${VAR})", draft["env"],
                                "A profile may name an environment variable instead of a value; E2A casts it with the key's "
                                "type when the profile is loaded."))
        if spec.get("secret") and not draft["env"]:
            add.append('<p class="sc-hint">A secret: in a profile use a placeholder. A literal value is accepted with a '
                       "warning.</p>")
        field = f"{where}|text"
        if spec["type"] == "boolean" and not draft["env"]:
            add.append(h.switch(field, "Value", bool(draft["text"])))
        elif spec["type"] in ("array", "object") and not draft["env"]:
            add.append(h.wrap(field, "Value (JSON)", h.area(field, draft["text"], 4), error=wrong))
        else:
            add.append(h.wrap(field, "Placeholder" if draft["env"] else "Value", h.text(
                field, str(draft["text"]), spec.get("default_text") or "(no default)"),
                "${VAR} or ${VAR:-default}" if draft["env"] else "", error=wrong))
        add.append(h.bar(h.button(f"{'Change' if key in settings else 'Set'} {key}", f"{where}|set", main=True,
                                  off=ready is None)))
    return "".join(html) + f'<div class="sc-inside"><h4>Add or change a setting</h4>{"".join(add)}</div>'


# ---------------------------------------------------------------------------- the two forms
def _profile(state: dict, name: str, value) -> str:
    spec, data = cs.document()["profile"], state["data"]
    shipped, clouds = spec["shipped"], spec["json_schema"]["properties"]["cloud"]["x-suggestions"]

    def text(field):
        return str(value) if name == field else data.get(field, "")
    typed = {f: text(f) for f in ("name", "provider", "description")}
    data["name"] = typed["name"].strip()
    extends = text("extends")
    cloud = text("cloud") if text("cloud") in clouds else ""
    if extends:
        data["extends"] = extends
    else:
        data.pop("extends", None)
    for field, given in (("provider", typed["provider"].strip()), ("cloud", cloud)):
        if given:
            data[field] = given
        elif data.get(field) != "":                     # an explicit "" (as in the shipped profile) stays
            data.pop(field, None)
    if typed["description"]:
        data["description"] = typed["description"]
    else:
        data.pop("description", None)
    out = [h.wrap("name", "Name *", h.text("name", typed["name"])),
           h.wrap("extends", "Extends", h.select("extends", [("", "(nothing)"), *((s, s) for s in dict.fromkeys(
               [*shipped, *([extends] if extends else [])]))], extends),
                  "A profile that extends another inherits its provider, bindings and config; this one's values win."),
           h.wrap("provider", "Provider" + ("" if extends else " *"), h.text(
               "provider", typed["provider"], f"inherited from {extends}" if extends else ""),
               "The provider this profile binds (simulated, a managed model service, ...)."),
           h.wrap("cloud", "Cloud", h.select("cloud", [("", "(none)"), *((c, c) for c in clouds)], cloud)),
           h.wrap("description", "Description", h.text("description", typed["description"]))]
    for field, label in (("features", "Features it provides"), ("recommends", "Features it recommends (missing ones warn)")):
        chosen = list(value) if name == field else list(data.get(field) or [])
        if chosen or field in data:
            data[field] = chosen
        out.append(h.wrap(field, label, h.ticks(field, chosen, chosen, add=True), group=True))

    lines = state["rows"]
    if name == "rows-add":
        lines.append({"seam": "", "class": ""})
    elif name.startswith("rows-remove|"):
        lines.pop(int(name.split("|")[1]))
    elif name.startswith("rows|"):
        _, i, column = name.split("|")
        lines[int(i)][column] = value
    bindings = {r["seam"]: r["class"] for r in lines if r["seam"]}
    if bindings or "bindings" in data:
        data["bindings"] = bindings
    unknown = [r["seam"] for r in lines if r["seam"] and r["seam"] not in spec["seams"]]
    out.append(h.box("Bindings", '<p class="sc-small">Which class serves each seam</p>' + h.rows(
        "rows", [("seam", "Seam"), ("class", "Class (package.module:ClassName)")], lines,
        {"seam": [*spec["seams"], *dict.fromkeys(unknown)]})))
    data.setdefault("config", {})
    out.append(h.box("Config", '<p class="sc-small">Settings this profile gives (below environment variables)</p>'
                     + _settings(state, data["config"], "config", True, (), name, value)))
    return "".join(out)


def _config(state: dict, name: str, value) -> str:
    data, scope = state["data"], state["scope"]
    out = [h.box("Settings", '<p class="sc-small">The config dict layer (below keyword arguments, above the environment)</p>'
                 + _settings(state, data, "top", False, ("scopes",), name, value))]
    scopes = data.get("scopes") or {}
    scope.setdefault("who", "tenant")
    scope.setdefault("name", "")
    if name in ("scope-who", "scope-name"):
        scope[name[6:]] = value
    elif name == "scope-add" and scope["name"].strip():
        scopes.setdefault(f'{scope["who"]}:{scope["name"].strip()}', {})
        data["scopes"], scope["name"] = scopes, ""
    elif name.startswith("scope-remove|"):
        scopes.pop(name.split("|", 1)[1], None)
    unscopable = tuple(cs.document()["scopes"]["unscopable"])
    parts = []
    for label in scopes:
        where = "scope " + label.replace("|", "/")
        body = _settings(state, scopes[label], where, False, (*unscopable, "scopes"), name, value)
        parts.append(h.fold(f"scope|{label}", f"`{label}` · {len(scopes[label] or {})} setting(s)", body + h.bar(
            h.button(f"Remove scope {label}", f"scope-remove|{label}"))))
    parts += [h.wrap("scope-who", "New scope", h.select("scope-who", [("tenant", "tenant"), ("agent", "agent")], scope["who"])),
              h.wrap("scope-name", "Tenant id or agent name", h.text("scope-name", scope["name"], "acme / triage")),
              h.bar(h.button("Add scope", "scope-add")),
              '<p class="sc-hint">' + h.rich(f"A scope may not set {', '.join(f'`{k}`' for k in unscopable)}: they identify or "
                                             "guard the request.") + "</p>"]
    if "scopes" in data and not data["scopes"]:
        data.pop("scopes")
    out.append(h.box("Scopes", '<p class="sc-small">Overlays applied per call, tenant first, then agent</p>' + "".join(parts)))
    return "".join(out)


def show(state: dict, name: str | None = None, value=None) -> dict:
    kind, data, preset = state["kind"], state["data"], PRESETS[state["preset"]]
    first = {}
    for p in PRESETS.values():
        first.setdefault(p["applies_to"], p["id"])
    form = [h.starts("Build", [(preset["id"] if k == kind else first[k], label) for k, label in KINDS.items()], preset["id"]),
            h.starts("Start from", [(i, p["title"]) for i, p in PRESETS.items() if p["applies_to"] == kind], preset["id"]),
            f'<p class="sc-small">{h.rich(preset["summary"])}</p>']
    if state["note"]:
        form.append(h.message("info", h.rich(state["note"])))
    form += [(_profile if kind == "profile" else _config)(state, name or "", value),
             h.bar(h.start("Reset", preset["id"])),
             h.fold("break", "Break a rule", '<p class="sc-small">Load an example that E2A refuses, to see how the builder and '
                    "the code respond.</p>" + h.starts("Rule", [("", "Choose a rule"), *(
                        (f"rule.{r['id']}", f"{r['id']}: {r['message']}") for r in BREAKABLE
                        if PRESETS[r["example"]["preset"]]["applies_to"] == kind)], ""))]

    problems = cs.check(kind, data)
    errors = [p for p in problems if p["kind"] == "error"]
    if errors:
        level, summary = "bad", f"{h.count(len(errors))}: E2A would refuse this."
    elif problems:
        level, summary = "warn", "E2A accepts this, with the notes below."
    else:
        level, summary = "good", "Valid: E2A accepts this, with no warnings."
    out = [h.message(level, summary)]
    if problems:
        rules = cs.rules()
        out.append(h.problems(
            f'<strong>{p["kind"]}</strong> <code>{h.escape(p["path"])}</code>: {h.rich(p["message"])} (<code>{p["rule"]}</code>'
            + (f' · {h.rich(by)}' if (by := rules[p["rule"]].get("enforced_by")) else "") + ")" for p in problems))
    text = json.dumps(data, indent=2)
    if kind == "profile":
        out.append(h.code("Profile", text, f'{data.get("name") or "profile"}.json'))
        names = sorted({m.group(1) for v in (data.get("config") or {}).values() if isinstance(v, str)
                        for m in re.finditer(r"\$\{([A-Z0-9_]+)", v)})
        out.append("<p><strong>Environment variables it reads:</strong> "
                   + (", ".join(f"<code>{n}</code>" for n in names) or "none") + "</p>")
        out.append('<p class="sc-small">' + h.rich(
            f"Use it with `E2A_PROVIDER_PROFILE={data.get('name') or '<name>'}` and the file in a profiles folder of a "
            "registered provider package, or load it by path.") + "</p>")
    else:
        out.append(h.code("Config dict", text, "config.json"))
        lines = cs.env_lines({k: v for k, v in data.items() if k != "scopes"})
        out.append(h.code("The same settings as environment variables",
                          "\n".join(lines) or "# none of these settings has an environment variable"))
        out.append('<p class="sc-small">Scopes and objects have no environment variable: they live in the config dict.</p>')
    steps = "".join(f"<li>{h.rich(s)}</li>" for s in cs.document()["resolution_order"])
    out.append(h.fold("order", "How E2A resolves a value", f"<ol>{steps}</ol>"))
    return {"form": "".join(form), "out": "".join(out), "summary": summary}
