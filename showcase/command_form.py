"""The Request builder's "Continue a project" mode: compose a continuing A2C command line.

Nothing runs. The commands, their options, the checks between options and the ready command
lines come from x-commands in the pinned A2C request schema (schema 1.1, A2C v1.12.0). A2C
reads the options from each command's own argparse parser, and its smoke test proves each
scenario is accepted, and each rule's example refused, by the command's own argument checks.
"""
from __future__ import annotations

import copy
import json

import streamlit as st

from showcase import request_schema as rs

TALL = {"prompt", "reason"}                      # free text that reads better in a text area


def _load(scenario_id: str, options: dict | None = None, note: str | None = None) -> None:
    sc = rs.command_scenario(scenario_id)
    st.session_state.cm_scenario = scenario_id
    st.session_state.cm_options = copy.deepcopy(options if options is not None else sc["options"])
    st.session_state.cm_gen = st.session_state.get("cm_gen", 0) + 1
    st.session_state.cm_note = note


def _init() -> None:
    if "cm_scenario" not in st.session_state:
        wanted = st.query_params.get("command")
        ids = [s["id"] for s in rs.command_scenarios()]
        _load(wanted if wanted in ids else ids[0])


def _hidden(name: str, options: dict) -> dict[str, str]:
    """{option: the rule's message} for options the rules hide now."""
    return {e["effect"]["hide"]: e["rule"]["message"] for e in rs.command_effects(name, options)
            if "hide" in e["effect"]}


def _widget(o: dict, value, key: str):
    label = o["flag"] or o["dest"]
    label = f"{label} *" if o["required"] else label
    help_text = (o["help"] + (f"\n\nDefault: `{o['default']}`" if "default" in o else "")).strip() or None
    if o["kind"] == "flag":
        return st.toggle(label, value=bool(value), help=help_text, key=key)
    if o["kind"] == "list":
        text = st.text_area(label, value="\n".join(map(str, value or [])), help=(help_text or "") + "\n\nOne per line.",
                            key=key, height=80, placeholder=o.get("metavar", ""))
        return [line.strip() for line in text.splitlines() if line.strip()]
    if o.get("choices"):
        choices = [None] + list(o["choices"])
        return st.selectbox(label, choices, index=choices.index(value) if value in choices else 0, help=help_text,
                            key=key, format_func=lambda v: "(not set)" if v is None else str(v))
    if o["type"] == "integer":
        chosen = st.number_input(label, value=value if isinstance(value, int) else None, step=1, help=help_text,
                                 key=key, placeholder=f"(not set; default {o.get('default', '')})")
        return int(chosen) if chosen is not None else None
    placeholder = str(o.get("default", o.get("metavar", "")))
    if o["dest"] in TALL:
        return st.text_area(label, value=value or "", help=help_text, key=key, height=80,
                            placeholder=placeholder).strip()
    return st.text_input(label, value=value or "", help=help_text, key=key, placeholder=placeholder).strip()


def render() -> None:
    _init()
    by_command: dict[str, list[dict]] = {}
    for s in rs.command_scenarios():
        by_command.setdefault(s["command"], []).append(s)
    current = rs.command_scenario(st.session_state.cm_scenario)
    gen = st.session_state.cm_gen

    pick1, pick2 = st.columns([1, 2])
    name = pick1.radio("Command", list(by_command), index=list(by_command).index(current["command"]),
                       key=f"cm_cmd{gen}", format_func=lambda c: f"`{c}`")
    ids = [s["id"] for s in by_command[name]]
    titles = {s["id"]: s["title"] for s in by_command[name]}
    chosen = pick2.selectbox("Scenario", ids, index=ids.index(current["id"]) if current["id"] in ids else 0,
                             format_func=titles.get, key=f"cm_sc{gen}")
    if chosen != st.session_state.cm_scenario:
        _load(chosen)
        st.rerun()
    sc = rs.command_scenario(st.session_state.cm_scenario)
    spec = rs.commands()[name]
    pick2.caption(sc["summary"])
    if st.session_state.get("cm_note"):
        st.info(st.session_state.cm_note)

    form_col, out_col = st.columns([3, 2], gap="large")
    options = dict(st.session_state.cm_options)
    hidden = _hidden(name, options)
    with form_col:
        st.markdown(f"**`{name}`**: {spec['summary']}")
        main = [o for o in spec["options"] if o["required"] or o["dest"] in sc["options"]]
        more = [o for o in spec["options"] if o not in main]
        new: dict = {}

        def show(o):
            if o["dest"] in hidden:
                return
            value = _widget(o, options.get(o["dest"]), f"cm{gen}:{o['dest']}")
            if value not in (None, False, "", []):
                new[o["dest"]] = value
        with st.container(border=True):
            for o in main:
                show(o)
        if more:
            with st.expander(f"More options ({len([o for o in more if o['dest'] not in hidden])})"):
                for o in more:
                    show(o)
        if hidden:
            reasons: dict[str, list[str]] = {}
            for dest, why in hidden.items():
                reasons.setdefault(why, []).append(f"`{dest}`")
            st.caption("Not offered now: " + "; ".join(f"{', '.join(d)} ({why})" for why, d in reasons.items()))
        b1, b2 = st.columns(2)
        if b1.button("Reset to the scenario", icon=":material/restart_alt:", key="cm_reset"):
            _load(sc["id"])
            st.rerun()
        breakable = [r for r in rs.command_rules() if r["kind"] == "error"
                     and rs.command_scenario(r["example"]["scenario"])["command"] == name]
        if breakable:
            with b2.popover("Break a rule", icon=":material/rule:"):
                st.caption("Load options that break one rule, to see how the builder and the command respond.")
                rule = st.selectbox("Rule", breakable, format_func=lambda r: f"{r['id']}: {r['message']}",
                                    key=f"cm_break{gen}")
                if st.button("Load the example", key="cm_break_go"):
                    base = rs.command_scenario(rule["example"]["scenario"])
                    _load(base["id"], rs.apply_command_example(base["options"], rule["example"]),
                          note=f"Loaded scenario **{base['title']}**, changed to break rule `{rule['id']}`.")
                    st.rerun()

    st.session_state.cm_options = new
    if _hidden(name, new) != hidden and st.session_state.get("cm_reruns", 0) < 3:   # a toggle changed what is offered
        st.session_state.cm_reruns = st.session_state.get("cm_reruns", 0) + 1
        st.rerun()
    st.session_state.cm_reruns = 0
    errors = rs.validate_command(name, new)
    notes = [e["rule"]["message"] for e in rs.command_effects(name, new) if "note" in e["effect"]]

    with out_col:
        if errors:
            st.error(f"{len(errors)} problem{'s' if len(errors) > 1 else ''}: the command would refuse these options.")
            for e in errors:
                by = f" · enforced by `{e['enforced_by']}`" if e.get("enforced_by") else ""
                st.markdown(f"- `{e['path']}`: {e['message']} (`{e['rule']}`{by})")
        else:
            st.success("Valid: the options and the checks between them are met.")
        for n in notes:
            st.caption(f"Note: {n}.")
        st.markdown("**Command line**")
        line = rs.command_line(name, new)
        st.code(line, language="bash", wrap_lines=True)
        if name == "aidlc-build" and new.get("request"):
            st.caption("Compose the request file itself in **A new request** mode above.")
        if name == "aidlc-session":
            st.caption("The session then reads requests on stdin: `/read PATH`, `/refresh`, `/quit`, or a question.")
        with st.expander("The options as JSON"):
            st.code(json.dumps(new, indent=2), language="json")
        st.download_button("Download the command", line + "\n", file_name=f"{sc['id']}.sh", mime="text/x-shellscript",
                           icon=":material/download:", key="cm_download")
