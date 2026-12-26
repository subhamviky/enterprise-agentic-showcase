"""A new request: compose what an AI-DLC build, a G2C generator or a P0 scaffold takes, from A2C's request schema."""
from __future__ import annotations

import copy
import json

from showcase import request_schema as rs
from showcase.tools import html as h
from showcase.tools.command import CORRECTED, _problem

SECTIONS = {"context": "Context (P0)", "harness": "Harness (G2C)", "prompt": "Prompt", "delivery": "Delivery (A2C)",
            "request": "Request"}
ENTRIES = {"aidlc-build": "AI-DLC build", "g2c-generate": "G2C class generation", "p0-bootstrap": "P0 scaffold"}
BREAKABLE = [r for r in rs.rules() if r["kind"] == "error" and "example" in r]
STARTS = {**{s["id"]: {"scenario": s["id"]} for s in rs.scenarios()},
          **{f"rule.{r['id']}": {"scenario": r["example"]["scenario"]} for r in BREAKABLE}}


def start(start_id: str) -> dict:
    if start_id.startswith("rule."):
        rule = next(r for r in BREAKABLE if r["id"] == start_id[5:])
        base = rs.scenario(rule["example"]["scenario"])
        state = {"scenario": base["id"], "request": rs.apply_example(base["request"], rule["example"]), "bad": {},
                 "note": f"Loaded scenario **{base['title']}**, changed to break rule `{rule['id']}`."}
        trial = copy.deepcopy(state)
        show(trial)
        if not rs.validate(trial["request"], base["entry"]):
            state["note"] += CORRECTED.format(rs.validate(state["request"], base["entry"])[0]["message"])
        return state
    return {"scenario": start_id, "request": copy.deepcopy(rs.scenario(start_id)["request"]), "bad": {}, "note": None}


class Form:
    """Draws the fields of one request and collects their values into self.request."""

    def __init__(self, entry: str, state: dict, preset: dict, edit: dict):
        self.entry, self.preset, self.edit, self.bad = entry, preset, edit, state["bad"]
        self.request, self.locked = rs.derive(state["request"], entry)
        self.effects = rs.ui_effects(self.request, entry)
        self.hidden = {e["target"] for e in self.effects if e["kind"] == "hide"}
        self.options = {e["target"]: e["effect"]["values"] for e in self.effects if e["kind"] == "options"}
        self.required = {e["target"] for e in self.effects if e["kind"] == "require"}

    def set(self, path: str, value) -> None:
        rs.put(self.request, path, value if rs.present(value) or value is False or value == 0 else rs.MISSING)

    def typed(self, path: str, current, show, read, wrong: str) -> tuple[str, str]:
        """(text to show, what is wrong) for a box whose text must be read: JSON or a number."""
        if path in self.edit:
            text = self.edit[path]
            self.bad.pop(path, None)
            try:
                current = read(text) if text.strip() else rs.MISSING
            except ValueError as error:
                detail = f": {error.msg} (line {error.lineno})" if isinstance(error, json.JSONDecodeError) else ""
                self.bad[path] = [text, f"`{path}` is not {wrong}{detail}; the last valid value is kept."]
        self.set(path, current)
        if path in self.bad:
            return tuple(self.bad[path])
        return "" if current is rs.MISSING else show(current), ""

    def field(self, path: str, prop: dict, required: bool) -> str:
        node = rs.deref(prop)
        title = node.get("title", path.split(".")[-1])
        required = required or path in self.required
        label, hint = f"{title} *" if required else title, node.get("description", "")
        current, kind = rs.get(self.request, path), node.get("type")

        if path in self.locked or node.get("x-derived"):
            why = self.locked.get(path) or f"set by the build ({node['x-derived']})"
            value = "" if current is rs.MISSING else h.shown(current)
            return h.wrap(path, f"{title} 🔒", h.text(path, value, "derived by the build", locked=True), why, path)

        if kind == "object" and node.get("properties") and not node.get("x-free"):
            add = ""
            if not required and rs.get(self.preset, path) is rs.MISSING:
                on = bool(self.edit.get(f"add|{path}", current is not rs.MISSING))
                add = h.switch(f"add|{path}", f"Add: {title}", on, hint, path)
                if not on:
                    self.set(path, rs.MISSING)
                    return add
            inside = self.group(path, node)
            if rs.get(self.request, path) is rs.MISSING:
                rs.put(self.request, path, {})
            heading = f"h{min(3 + path.count('.'), 6)}"
            return add + f'<div class="sc-inside" data-id="in|{path}"><{heading}>{h.escape(title)}</{heading}>{inside}</div>'

        items = rs.deref(node.get("items", {})) if kind == "array" else {}
        if kind == "object" or (kind == "array" and items.get("type") == "object"):
            text, error = self.typed(path, current, lambda v: json.dumps(v, indent=2), json.loads, "valid JSON")
            control = h.area(path, text, 8 if kind == "array" else 4, "{}" if kind == "object" else "[]")
            return h.wrap(path, label, control, hint, path, error, note="Edited as JSON.")

        if kind == "array":
            choices = self.options.get(path) or items.get("enum") or node.get("x-suggestions")
            value = current if isinstance(current, list) else []
            if choices:
                fixed = bool(self.options.get(path) or items.get("enum"))
                if path in self.edit:
                    value = [v for v in self.edit[path] if not fixed or v in choices or v in value]
                self.set(path, value)
                every = list(dict.fromkeys([*choices, *value]))
                return h.wrap(path, label, h.ticks(path, every, value, choices if fixed else None, add=not fixed), hint,
                              path, group=True)
            text = self.edit.get(path, "\n".join(value))
            self.set(path, [line.strip() for line in text.splitlines() if line.strip()])
            return h.wrap(path, label, h.area(path, text, 3), hint, path, note="One per line.")

        if "enum" in node:
            choices = list(self.options.get(path) or node["enum"])
            if not required and rs.get(self.preset, path) is rs.MISSING:
                choices = [""] + choices
            if path in self.edit:
                current = next((c for c in choices if str(c) == self.edit[path]), choices[0])
            if current not in choices:
                current = choices[0]
            self.set(path, rs.MISSING if current == "" else current)
            default = node.get("default")
            unset = f"(not set{f'; the build uses {default}' if default else ''})"
            return h.wrap(path, label, h.select(path, [(c, unset if c == "" else c) for c in choices], current), hint, path)

        if kind == "boolean":
            default = node.get("default", False)
            value = bool(self.edit.get(path, current if isinstance(current, bool) else default))
            if value != default or current is not rs.MISSING:
                self.set(path, value)
            return h.switch(path, label, value, hint, path)

        if kind in ("integer", "number"):
            number = isinstance(current, (int, float)) and not isinstance(current, bool)
            text, error = self.typed(path, current if number else rs.MISSING, str, int if kind == "integer" else float,
                                     "a whole number" if kind == "integer" else "a number")
            return h.wrap(path, label, h.text(path, text, "(not set)", mode="decimal"), hint, path, error)

        text = self.edit.get(path, current if isinstance(current, str) else "")
        self.set(path, text.strip())
        return h.wrap(path, label, h.text(path, text, str(node.get("default", ""))), hint, path)

    def group(self, base: str, node: dict, names: list[str] | None = None) -> str:
        props, required = node.get("properties", {}), set(node.get("required", []))
        if not base:
            required |= set(rs.entries()[self.entry].get("required", []))
        parts = {True: [], False: []}
        paths = [(n, f"{base}.{n}" if base else n) for n in (names if names is not None else props)]
        for main in (True, False):
            for name, path in paths:
                if path in self.hidden:
                    self.set(path, rs.MISSING)
                elif (name in required or rs.get(self.preset, path) is not rs.MISSING or path in self.required) == main:
                    parts[main].append(self.field(path, props[name], name in required))
        more = parts[False]
        return "".join(parts[True]) + (h.fold(f"more|{base}|{(names or [''])[0]}", f"More fields ({len(more)})", "".join(more))
                                       if more else "")


def _sections(root: dict) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for name, prop in root["properties"].items():
        out.setdefault(rs.deref(prop).get("x-section", root.get("x-section", "request")), []).append(name)
    return {s: out[s] for s in SECTIONS if s in out}


def show(state: dict, name: str | None = None, value=None) -> dict:
    scenario = rs.scenario(state["scenario"])
    entry, edit = scenario["entry"], {name: value} if name else {}
    root = rs.defs()[rs.entries()[entry]["def"]]
    for _ in range(4):                                  # an edit can change what the rules hide, lock or offer
        form = Form(entry, state, scenario["request"], edit)
        fields = "".join(h.fold(f"part|{section}", SECTIONS[section], form.group("", root, names), opened=n == 0)
                         for n, (section, names) in enumerate(_sections(root).items()))
        state["request"], edit = form.request, {}
        if rs.ui_effects(rs.derive(form.request, entry)[0], entry) == form.effects:
            break
    request = state["request"]

    first = {}
    for s in rs.scenarios():
        first.setdefault(s["entry"], s["id"])
    left = [h.starts("Entry point", [(scenario["id"] if e == entry else i, ENTRIES[e]) for e, i in first.items()],
                     scenario["id"]),
            h.starts("Scenario", [(s["id"], s["title"]) for s in rs.scenarios() if s["entry"] == entry], scenario["id"]),
            f'<p class="sc-small">{h.rich(scenario["summary"])}</p>']
    if state["note"]:
        left.append(h.message("info", h.rich(state["note"])))
    left += [fields, h.bar(h.start("Reset to the scenario", scenario["id"])),
             h.fold("break", "Break a rule", '<p class="sc-small">Load a request that breaks one rule, to see how the builder '
                    "and the code respond.</p>" + h.starts("Rule", [("", "Choose a rule"), *(
                        (f"rule.{r['id']}", f"{r['id']}: {r['message']}") for r in BREAKABLE
                        if rs.scenario(r["example"]["scenario"])["entry"] == entry)], ""))]

    errors = rs.validate(request, entry)
    if errors:
        summary = f"{h.count(len(errors))}: the code would refuse this request."
        out = [h.message("bad", summary), h.problems(_problem(e) for e in errors)]
    else:
        summary = "Valid: every rule in the schema is met."
        out = [h.message("good", summary)]
    phases = "".join(
        f'<li>Phase {p["phase"]}: {h.rich(p["name"])}: <strong class="sc-{"yes" if p["runs"] else "no-run"}">'
        f'{"runs" if p["runs"] else "skipped"}</strong>{h.rich(f" ({p["note"]})" if p.get("note") else "")}</li>'
        for p in scenario["phases"])
    out.append(f"<p><strong>What would run</strong></p><ul>{phases}</ul>")
    if entry == "aidlc-build":
        always = rs.always_added_nfrs()
        extra = [n for n in rs.get(request, "a2c_sdlc.mandatory_nfrs", []) if n not in always]
        out.append("<p><strong>NFRs in the generated service:</strong> " + h.escape(
            ", ".join(always) + " (always added)" + (", plus " + ", ".join(extra) if extra else "")) + "</p>")
    if scenario.get("config"):
        out.append(f'<p><strong>Bootstrapper config:</strong> <code>{h.escape(json.dumps(scenario["config"]))}</code></p>')
    out.append(h.code("Request", json.dumps(request, indent=2), "request.json",
                      "Valid or not: the problems above are listed for a reason."))
    out.append(h.code("Command", rs.entries()[entry]["command"]))
    now = ['<p class="sc-small">UI rules from the schema that apply to the current values.</p>']
    for title, text in (
            ("Locked (derived)", "; ".join(f"`{p}` {why}" for p, why in form.locked.items())),
            ("Hidden", ", ".join(f"`{p}`" for p in sorted(form.hidden))),
            ("Choices narrowed", "; ".join(f"`{p}` to {', '.join(v)}" for p, v in form.options.items()))):
        if text:
            now.append(f"<p><strong>{title}:</strong> {h.rich(text)}</p>")
    out.append(h.fold("now", "How the form is behaving now", "".join(now)))
    return {"form": "".join(left), "out": "".join(out), "summary": summary}
