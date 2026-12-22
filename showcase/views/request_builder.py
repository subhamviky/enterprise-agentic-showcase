"""Request builder: compose an A2C / G2C / P0 request in a form driven by A2C's request schema,
or (Continue a project) a continuing command line: aidlc-build --upgrade, aidlc-change,
aidlc-session, aidlc-verify, aidlc-provenance. The second mode is showcase/command_form.py.

Nothing runs. The form, its checks and its dynamic behaviour (hidden fields, locked fields,
offered values) all come from data/request_builder/a2c-request.schema.json, a pinned copy of
a2c-framework's schema; no framework code is imported.
"""
from __future__ import annotations

import copy
import json

import streamlit as st

from showcase import command_form, request_schema as rs
from showcase.ui import header

SECTION_LABELS = {"context": "Context (P0)", "harness": "Harness (G2C)", "prompt": "Prompt",
                  "delivery": "Delivery (A2C)", "request": "Request"}
SECTION_ORDER = list(SECTION_LABELS)
ENTRY_LABELS = {"aidlc-build": "AI-DLC build", "g2c-generate": "G2C class generation", "p0-bootstrap": "P0 scaffold"}


# ---------------------------------------------------------------------------- state
def _load(scenario_id: str, request: dict | None = None, note: str | None = None) -> None:
    sc = rs.scenario(scenario_id)
    st.session_state.rb_scenario = scenario_id
    st.session_state.rb_request = copy.deepcopy(request if request is not None else sc["request"])
    st.session_state.rb_gen = st.session_state.get("rb_gen", 0) + 1
    st.session_state.rb_note = note


def _init() -> None:
    if "rb_scenario" not in st.session_state:
        wanted = st.query_params.get("scenario")
        ids = [s["id"] for s in rs.scenarios()]
        _load(wanted if wanted in ids else ids[0])


# ---------------------------------------------------------------------------- one field
class Form:
    """Renders the fields of one request and collects their values into self.request."""

    def __init__(self, entry: str, request: dict, preset: dict):
        self.entry = entry
        self.preset = preset
        self.request, self.locked = rs.derive(request, entry)
        effects = rs.ui_effects(self.request, entry)
        self.hidden = {e["target"] for e in effects if e["kind"] == "hide"}
        self.options = {e["target"]: e["effect"]["values"] for e in effects if e["kind"] == "options"}
        self.required = {e["target"] for e in effects if e["kind"] == "require"}
        self.effects = effects
        self.gen = st.session_state.rb_gen

    def key(self, path: str, *extra) -> str:
        return f"rb{self.gen}:{path}:" + ":".join(map(str, extra))

    def set(self, path: str, value) -> None:
        rs.put(self.request, path, value if rs.present(value) or value is False or value == 0 else rs.MISSING)

    def field(self, path: str, prop: dict, required: bool) -> None:
        node = rs.deref(prop)
        if path in self.hidden:
            self.set(path, rs.MISSING)
            return
        title = node.get("title", path.split(".")[-1])
        required = required or path in self.required
        label = f"{title} *" if required else title
        help_text = (node.get("description", "") + f"\n\nField: `{path}`").strip()
        current = rs.get(self.request, path)
        kind = node.get("type")

        if path in self.locked or node.get("x-derived"):
            why = self.locked.get(path) or f"set by the build ({node['x-derived']})"
            shown = "" if current is rs.MISSING else (current if isinstance(current, str) else json.dumps(current))
            st.text_input(f"{title} 🔒", value=shown, disabled=True, help=f"{why}\n\nField: `{path}`",
                          key=self.key(path, "locked", shown), placeholder="derived by the build")
            return

        if kind == "object" and node.get("properties") and not node.get("x-free"):
            in_preset = rs.get(self.preset, path) is not rs.MISSING
            if not required and not in_preset:
                if not st.checkbox(f"Add: {title}", value=current is not rs.MISSING, key=self.key(path, "add"),
                                   help=help_text):
                    self.set(path, rs.MISSING)
                    return
            with st.container(border=True):
                st.markdown(f"**{title}**")
                self.group(path, node)
            if rs.get(self.request, path) is rs.MISSING:
                rs.put(self.request, path, {})
            return

        items = rs.deref(node.get("items", {})) if kind == "array" else {}
        if kind == "object" or (kind == "array" and items.get("type") == "object"):
            empty = {} if kind == "object" else []
            text = st.text_area(label, value=json.dumps(current, indent=2) if current is not rs.MISSING else "",
                                key=self.key(path), help=help_text + "\n\nEdited as JSON.",
                                height=180 if kind == "array" else 100, placeholder=json.dumps(empty))
            if text.strip():
                try:
                    self.set(path, json.loads(text))
                except json.JSONDecodeError as error:
                    st.error(f"`{path}` is not valid JSON: {error.msg} (line {error.lineno}); the last valid value "
                             "is kept.")
            else:
                self.set(path, rs.MISSING)
            return

        if kind == "array":
            choices = self.options.get(path) or items.get("enum") or node.get("x-suggestions")
            if choices:
                value = current if isinstance(current, list) else []
                fixed = bool(self.options.get(path) or items.get("enum"))
                allowed = set(choices) if fixed else None
                options = list(dict.fromkeys(list(choices) + value))     # a value not allowed stays, marked
                chosen = st.multiselect(label, options, default=value, help=help_text, key=self.key(path, *options),
                                        accept_new_options=not fixed,
                                        format_func=lambda v: v if allowed is None or v in allowed
                                        else f"{v} (not allowed here)")
                self.set(path, chosen)
            else:
                text = st.text_area(label, value="\n".join(current) if isinstance(current, list) else "",
                                    key=self.key(path), help=help_text + "\n\nOne per line.", height=80)
                self.set(path, [line.strip() for line in text.splitlines() if line.strip()])
            return

        if "enum" in node:
            options = list(self.options.get(path) or node["enum"])
            optional = not required and rs.get(self.preset, path) is rs.MISSING
            if optional:
                options = [None] + options
            index = options.index(current) if current in options else 0
            default = node.get("default")
            chosen = st.selectbox(label, options, index=index, help=help_text, key=self.key(path, *options),
                                  format_func=lambda v: f"(not set{f'; the build uses {default}' if default else ''})"
                                  if v is None else str(v))
            self.set(path, chosen if chosen is not None else rs.MISSING)
            return

        if kind == "boolean":
            default = node.get("default", False)
            value = current if isinstance(current, bool) else default
            chosen = st.toggle(label, value=value, help=help_text, key=self.key(path))
            if chosen != default or current is not rs.MISSING:
                self.set(path, chosen)
            return

        if kind in ("integer", "number"):
            value = current if isinstance(current, (int, float)) and not isinstance(current, bool) else None
            step = 1 if kind == "integer" else 0.05
            chosen = st.number_input(label, value=value, step=step, help=help_text, key=self.key(path),
                                     placeholder="(not set)")
            if chosen is not None and kind == "integer":
                chosen = int(chosen)
            self.set(path, chosen if chosen is not None else rs.MISSING)
            return

        text = st.text_input(label, value=current if isinstance(current, str) else "", help=help_text,
                             key=self.key(path), placeholder=str(node.get("default", "")))
        self.set(path, text.strip())

    def group(self, base: str, node: dict, names: list[str] | None = None) -> None:
        props = node.get("properties", {})
        required = set(node.get("required", []))
        if not base:
            required |= set(rs.entries()[self.entry].get("required", []))
        names = names if names is not None else list(props)
        main, more = [], []
        for name in names:
            path = f"{base}.{name}" if base else name
            if path in self.hidden:
                self.set(path, rs.MISSING)
                continue
            shown = name in required or rs.get(self.preset, path) is not rs.MISSING or path in self.required
            (main if shown else more).append(name)
        for name in main:
            self.field(f"{base}.{name}" if base else name, props[name], name in required)
        if more:
            with st.expander(f"More fields ({len(more)})"):
                for name in more:
                    self.field(f"{base}.{name}" if base else name, props[name], name in required)


def _sections(root: dict) -> dict[str, list[str]]:
    default = root.get("x-section", "request")
    out: dict[str, list[str]] = {}
    for name, prop in root["properties"].items():
        out.setdefault(rs.deref(prop).get("x-section", default), []).append(name)
    return {s: out[s] for s in SECTION_ORDER if s in out}


# ---------------------------------------------------------------------------- page
header("Request builder", "explore",
       intro="Compose the request an AI-DLC build, a G2C generator or a P0 scaffold takes, or the command that "
             "continues a project: upgrade, change, session, gate, provenance. The fields, the checks and the way "
             "fields appear, lock or narrow their choices come from A2C's request schema. Nothing runs: you get the "
             "request as JSON or the command line, and what would run.")
src = rs.source()
st.caption(f"Schema: a2c-framework {src['release']} · commit [{src['commit'][:7]}]({src['url']}) · "
           f"schema version {rs.document()['schema_version']} · checked against A2C's code by its "
           "`smoke_test_request_schema`.")
MODES = ["A new request", "Continue a project"]
mode = st.segmented_control("Mode", MODES, default=MODES[1] if "command" in st.query_params else MODES[0],
                            key="rb_mode", label_visibility="collapsed")
if mode == MODES[1]:
    command_form.render()
    st.stop()
_init()

by_entry: dict[str, list[dict]] = {}
for s in rs.scenarios():
    by_entry.setdefault(s["entry"], []).append(s)
current = rs.scenario(st.session_state.rb_scenario)

pick1, pick2 = st.columns([1, 2])
entry = pick1.radio("Entry point", list(by_entry), index=list(by_entry).index(current["entry"]),
                    format_func=ENTRY_LABELS.get, key=f"rb_entry{st.session_state.rb_gen}")
ids = [s["id"] for s in by_entry[entry]]
titles = {s["id"]: s["title"] for s in by_entry[entry]}
chosen = pick2.selectbox("Scenario", ids, index=ids.index(current["id"]) if current["id"] in ids else 0,
                         format_func=titles.get, key=f"rb_sc{st.session_state.rb_gen}")
if chosen != st.session_state.rb_scenario:
    _load(chosen)
    st.rerun()

sc = rs.scenario(st.session_state.rb_scenario)
pick2.caption(sc["summary"])
if st.session_state.get("rb_note"):
    st.info(st.session_state.rb_note)

form_col, out_col = st.columns([3, 2], gap="large")
root = rs.defs()[rs.entries()[entry]["def"]]
with form_col:
    form = Form(entry, st.session_state.rb_request, sc["request"])
    sections = _sections(root)
    tabs = st.tabs([SECTION_LABELS[s] for s in sections])
    for tab, (section, names) in zip(tabs, sections.items()):
        with tab:
            form.group("", root, names)
    b1, b2 = st.columns(2)
    if b1.button("Reset to the scenario", icon=":material/restart_alt:"):
        _load(sc["id"])
        st.rerun()
    breakable = [r for r in rs.rules() if r["kind"] == "error" and "example" in r
                 and rs.scenario(r["example"]["scenario"])["entry"] == entry]
    with b2.popover("Break a rule", icon=":material/rule:"):
        st.caption("Load a request that breaks one rule, to see how the builder and the code respond.")
        rule = st.selectbox("Rule", breakable, format_func=lambda r: f"{r['id']}: {r['message']}",
                            key=f"rb_break{st.session_state.rb_gen}")
        if st.button("Load the example", key="rb_break_go"):
            base = rs.scenario(rule["example"]["scenario"])
            _load(base["id"], rs.apply_example(base["request"], rule["example"]),
                  note=f"Loaded scenario **{base['title']}**, changed to break rule `{rule['id']}`.")
            st.rerun()

request = form.request
st.session_state.rb_request = request
# The form was laid out from the values at the start of this run; when an answer changes what the rules hide, lock or
# offer, lay it out again from the new values (bounded, in case two rules ever disagree).
settled_effects = rs.ui_effects(rs.derive(request, entry)[0], entry)
if settled_effects != form.effects and st.session_state.get("rb_reruns", 0) < 3:
    st.session_state.rb_reruns = st.session_state.get("rb_reruns", 0) + 1
    st.rerun()
st.session_state.rb_reruns = 0
errors = rs.validate(request, entry)

with out_col:
    if errors:
        st.error(f"{len(errors)} problem{'s' if len(errors) > 1 else ''}: the code would refuse this request.")
        for e in errors:
            by = f" · enforced by `{e['enforced_by']}`" if e.get("enforced_by") else ""
            st.markdown(f"- `{e['path']}`: {e['message']} (`{e['rule']}`{by})")
    else:
        st.success("Valid: every rule in the schema is met.")

    st.markdown("**What would run**")
    for phase in sc["phases"]:
        mark = ":green[runs]" if phase["runs"] else ":gray[skipped]"
        note = f" ({phase['note']})" if phase.get("note") else ""
        st.markdown(f"- Phase {phase['phase']}: {phase['name']}: {mark}{note}")
    if entry == "aidlc-build":
        extra = [n for n in rs.get(request, "a2c_sdlc.mandatory_nfrs", []) if n not in rs.always_added_nfrs()]
        st.markdown("**NFRs in the generated service:** " + ", ".join(rs.always_added_nfrs())
                    + (" (always added), plus " + ", ".join(extra) if extra else " (always added)"))
    if sc.get("config"):
        st.markdown(f"**Bootstrapper config:** `{json.dumps(sc['config'])}`")

    with st.expander("How the form is behaving now"):
        st.caption("UI rules from the schema that apply to the current values.")
        if form.locked:
            st.markdown("**Locked (derived):** " + "; ".join(f"`{p}` {why}" for p, why in form.locked.items()))
        if form.hidden:
            st.markdown("**Hidden:** " + ", ".join(f"`{p}`" for p in sorted(form.hidden)))
        narrowed = {p: v for p, v in form.options.items()}
        if narrowed:
            st.markdown("**Choices narrowed:** " + "; ".join(f"`{p}` to {', '.join(v)}" for p, v in narrowed.items()))

    text = json.dumps(request, indent=2)
    st.markdown("**Request**")
    st.code(text, language="json", height=460)
    st.markdown("**Command**")
    st.code(rs.entries()[entry]["command"], language="bash", wrap_lines=True)
    st.download_button("Download request.json", text, file_name="request.json", mime="application/json",
                       icon=":material/download:", help="Valid or not: the problems above are listed for a reason.")
