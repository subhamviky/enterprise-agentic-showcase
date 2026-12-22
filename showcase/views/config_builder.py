"""Configuration builder: compose an E2A profile or config dict in a form driven by E2A's configuration schema.

Nothing runs and nothing is bound. The keys, their types and defaults, the seams, the scope rules and the checks
all come from data/config_builder/e2a-config.schema.json, a pinned copy of e2a-framework's schema; no framework
code is imported.
"""
from __future__ import annotations

import copy
import json
import re

import pandas as pd
import streamlit as st

from showcase import config_schema as cs
from showcase.ui import header

EMPTY = {"empty-profile": {"id": "empty-profile", "applies_to": "profile", "title": "An empty profile",
                           "summary": "Start from nothing: a name, and a provider or a profile to extend.",
                           "data": {"name": "my-profile", "extends": "simulated"}},
         "empty-config": {"id": "empty-config", "applies_to": "config", "title": "An empty config dict",
                          "summary": "Start from nothing: the settings a service passes as its config dict.",
                          "data": {}}}
KIND_LABELS = {"profile": "Profile (a file E2A loads by name)", "config": "Config dict (passed in code)"}
KIND_COLOR = {"error": "red", "warning": "orange", "builder": "blue"}


def _all_presets() -> dict[str, dict]:
    return {**{p["id"]: p for p in cs.presets()}, **EMPTY}


def _load(preset_id: str, data: dict | None = None, note: str | None = None) -> None:
    p = copy.deepcopy(_all_presets()[preset_id])
    st.session_state.cb_preset = preset_id
    st.session_state.cb_kind = p["applies_to"]
    st.session_state.cb_data = copy.deepcopy(data if data is not None else p["data"])
    st.session_state.cb_gen = st.session_state.get("cb_gen", 0) + 1
    st.session_state.cb_note = note


def _init() -> None:
    if "cb_preset" not in st.session_state:
        wanted = st.query_params.get("preset")
        _load(wanted if wanted in _all_presets() else cs.presets()[0]["id"])


def _k(*parts) -> str:
    return f"cb{st.session_state.cb_gen}:" + ":".join(map(str, parts))


def _show(value) -> str:
    return json.dumps(value) if not isinstance(value, str) else value


# ---------------------------------------------------------------------------- the settings editor
def _key_label(spec: dict) -> str:
    flags = (" 🔑" if spec.get("secret") else "") + (" ⛓" if spec.get("object") else "")
    return f"{spec['key']}{flags}"


def _value_widget(spec: dict, where: str, placeholders: bool):
    """A widget for one key's value; returns the value, or None when nothing valid was entered."""
    kind, default = spec["type"], spec.get("default")
    use_env = False
    if placeholders and spec.get("env"):
        use_env = st.toggle("Read it from an environment variable (${VAR})", value=bool(spec.get("secret")),
                            key=_k(where, spec["key"], "env"),
                            help="A profile may name an environment variable instead of a value; E2A casts it "
                                 "with the key's type when the profile is loaded.")
    if use_env:
        text = st.text_input("Placeholder", value=f"${{{spec['env']}}}", key=_k(where, spec["key"], "ph"),
                             help="${VAR} or ${VAR:-default}")
        return text.strip() if cs.is_placeholder(text) else None
    if spec.get("secret"):
        st.caption("A secret: in a profile use a placeholder. A literal value is accepted with a warning.")
    if kind == "boolean":
        return st.toggle("Value", value=bool(default), key=_k(where, spec["key"], "v"))
    if kind in ("integer", "number"):
        value = st.number_input("Value", value=default if isinstance(default, (int, float)) else None,
                                step=1 if kind == "integer" else 0.05, key=_k(where, spec["key"], "v"),
                                placeholder=spec.get("default_text", "(no default)"))
        return None if value is None else (int(value) if kind == "integer" else float(value))
    if kind in ("array", "object"):
        text = st.text_area("Value (JSON)", value=json.dumps(default if default is not None else
                                                             ([] if kind == "array" else {})),
                            key=_k(where, spec["key"], "v"), height=90)
        try:
            return json.loads(text)
        except json.JSONDecodeError as error:
            st.error(f"Not valid JSON: {error.msg}")
            return None
    text = st.text_input("Value", value="" if default is None else str(default), key=_k(where, spec["key"], "v"))
    return text if text != "" else None


def settings_editor(settings: dict, where: str, placeholders: bool, exclude: tuple = ()) -> None:
    """Show the settings in `settings` (changed in place on Set / Remove) and offer the registered keys.
    Keys in `exclude` are neither shown nor offered (scopes have their own editor)."""
    keys = cs.keys()
    shown = [k for k in settings if k not in exclude]
    if shown:
        rows = [{"key": k, "value": _show(settings[k]), "type": keys.get(k, {}).get("type", "?"),
                 "environment variable": keys.get(k, {}).get("env") or "—"} for k in shown]
        st.dataframe(rows, hide_index=True, use_container_width=True)
        gone = st.multiselect("Remove settings", shown, key=_k(where, "remove"), placeholder="Choose keys")
        if gone and st.button("Remove", key=_k(where, "remove-go")):
            for k in gone:
                settings.pop(k, None)
            st.rerun()
    else:
        st.caption("No settings yet: every key keeps its default.")

    groups = cs.document()["groups"]
    st.markdown("*Add or change a setting*")
    g1, g2 = st.columns([1, 2])
    group = g1.selectbox("Group", ["All groups"] + groups, key=_k(where, "group"))
    choices = [k for k, spec in keys.items() if k not in exclude and (group == "All groups" or spec["group"] == group)]
    key = g2.selectbox(f"Key ({len(choices)})", choices, key=_k(where, "key", group),
                       format_func=lambda k: _key_label(keys[k]))
    if not key:
        return
    spec = keys[key]
    default = spec.get("default_text") or ("(unset)" if spec.get("default") is None else _show(spec["default"]))
    scoped = "; ".join(f"{v} for {c}" for c, v in (spec.get("scoped_defaults") or {}).items())
    st.caption(f"**{spec['type']}** · default `{default}`{f' ({scoped})' if scoped else ''} · "
               f"env `{spec.get('env') or 'none'}` · {spec['group']} · registered by {spec['registered_by']}  \n"
               f"Read by: {spec['used_by']}")
    if spec.get("object"):
        seam = key in cs.document()["profile"]["seams"]
        st.info("An object, not a value: " + ("bind it in the profile's Bindings." if seam else
                                              "the service sets it in code."))
        return
    value = _value_widget(spec, where, placeholders)
    label = "Change" if key in settings else "Set"
    if st.button(f"{label} {key}", key=_k(where, "set"), disabled=value is None, type="primary"):
        settings[key] = value
        st.rerun()


# ---------------------------------------------------------------------------- the two forms
def profile_form(data: dict) -> None:
    spec = cs.document()["profile"]
    c1, c2 = st.columns(2)
    data["name"] = c1.text_input("Name *", value=data.get("name", ""), key=_k("name")).strip()
    shipped = [None] + spec["shipped"]
    extends = c2.selectbox("Extends", shipped, index=shipped.index(data.get("extends")) if data.get("extends")
                           in shipped else 0, key=_k("extends"),
                           format_func=lambda v: "(nothing)" if v is None else v,
                           help="A profile that extends another inherits its provider, bindings and config; "
                                "this one's values win.")
    if extends:
        data["extends"] = extends
    else:
        data.pop("extends", None)
    provider = c1.text_input("Provider" + ("" if extends else " *"), value=data.get("provider", ""),
                             key=_k("provider"), placeholder="inherited from " + extends if extends else "",
                             help="The provider this profile binds (simulated, a managed model service, ...).")
    clouds = [None] + spec["json_schema"]["properties"]["cloud"]["x-suggestions"]
    cloud = c2.selectbox("Cloud", clouds, index=clouds.index(data.get("cloud") or None)
                         if (data.get("cloud") or None) in clouds else 0, key=_k("cloud"),
                         format_func=lambda v: "(none)" if v is None else v)
    for field, value in (("provider", provider.strip()), ("cloud", cloud)):
        if value:
            data[field] = value
        elif data.get(field) != "":                  # an explicit "" (as in the shipped profile) stays
            data.pop(field, None)
    description = st.text_input("Description", value=data.get("description", ""), key=_k("description"))
    if description:
        data["description"] = description
    else:
        data.pop("description", None)
    f1, f2 = st.columns(2)
    for col, field, label in ((f1, "features", "Features it provides"),
                              (f2, "recommends", "Features it recommends (missing ones warn)")):
        current = list(data.get(field) or [])
        chosen = col.multiselect(label, current, default=current, accept_new_options=True, key=_k(field))
        if chosen or field in data:
            data[field] = chosen

    st.markdown("**Bindings** · which class serves each seam")
    rows = pd.DataFrame([{"seam": s, "class": t} for s, t in (data.get("bindings") or {}).items()],
                        columns=["seam", "class"], dtype=object)
    edited = st.data_editor(rows, num_rows="dynamic", key=_k("bindings"), hide_index=True,
                            use_container_width=True,
                            column_config={"seam": st.column_config.SelectboxColumn("Seam", options=spec["seams"]),
                                           "class": st.column_config.TextColumn(
                                               "Class (package.module:ClassName)")})
    bindings = {r["seam"]: r["class"] for r in edited.to_dict("records") if r.get("seam")}
    if bindings or "bindings" in data:
        data["bindings"] = {s: (t if isinstance(t, str) else "") for s, t in bindings.items()}

    st.markdown("**Config** · settings this profile gives (below environment variables)")
    data.setdefault("config", {})
    settings_editor(data["config"], "config", placeholders=True)


def config_form(data: dict) -> None:
    st.markdown("**Settings** · the config dict layer (below keyword arguments, above the environment)")
    settings_editor(data, "top", placeholders=False, exclude=("scopes",))

    st.markdown("**Scopes** · overlays applied per call, tenant first, then agent")
    scopes = data.get("scopes") or {}
    unscopable = tuple(cs.document()["scopes"]["unscopable"])
    for label in list(scopes):
        with st.expander(f"`{label}` · {len(scopes[label] or {})} setting(s)"):
            settings_editor(scopes[label], f"scope-{label}", placeholders=False, exclude=unscopable + ("scopes",))
            if st.button(f"Remove scope {label}", key=_k("scope-rm", label)):
                scopes.pop(label)
                st.rerun()
    a1, a2, a3 = st.columns([1, 2, 1])
    who = a1.selectbox("New scope", ["tenant", "agent"], key=_k("scope-who"))
    name = a2.text_input("Tenant id or agent name", key=_k("scope-name"), placeholder="acme / triage")
    a3.write("")
    if a3.button("Add scope", key=_k("scope-add"), disabled=not name.strip()):
        data.setdefault("scopes", {}).setdefault(f"{who}:{name.strip()}", {})
        st.rerun()
    st.caption(f"A scope may not set {', '.join(f'`{k}`' for k in unscopable)}: they identify or guard the request.")
    if "scopes" in data and not data["scopes"]:
        data.pop("scopes")


# ---------------------------------------------------------------------------- page
header("Configuration builder", "explore",
       intro="Compose an E2A profile, or the config dict a service passes in code. The keys, their types, defaults "
             "and environment variables, the seams and the scope rules come from E2A's configuration schema. "
             "Nothing runs and nothing is bound: you get the JSON, the environment variables it uses, and what E2A "
             "would refuse or warn about.")
src = cs.source()
st.caption(f"Schema: e2a-framework {src['release']} · commit [{src['commit'][:7]}]({src['url']}) · "
           f"{len(cs.keys())} keys in {len(cs.document()['groups'])} groups · checked against E2A's code by its "
           "`tests/test_config_schema.py`.")
_init()

presets = _all_presets()
pick1, pick2 = st.columns([1, 2])
kinds = list(KIND_LABELS)
kind = pick1.radio("Build", kinds, index=kinds.index(st.session_state.cb_kind), format_func=KIND_LABELS.get,
                   key=f"cb_kind_pick{st.session_state.cb_gen}")
ids = [i for i, p in presets.items() if p["applies_to"] == kind]
chosen = pick2.selectbox("Start from", ids, index=ids.index(st.session_state.cb_preset)
                         if st.session_state.cb_preset in ids else 0, format_func=lambda i: presets[i]["title"],
                         key=f"cb_preset_pick{st.session_state.cb_gen}")
if chosen != st.session_state.cb_preset:
    _load(chosen)
    st.rerun()
pick2.caption(presets[chosen]["summary"])
if st.session_state.get("cb_note"):
    st.info(st.session_state.cb_note)

data = st.session_state.cb_data
form_col, out_col = st.columns([3, 2], gap="large")
with form_col:
    (profile_form if kind == "profile" else config_form)(data)
    b1, b2 = st.columns(2)
    if b1.button("Reset", icon=":material/restart_alt:", key="cb_reset"):
        _load(chosen)
        st.rerun()
    breakable = [r for r in cs.document()["rules"] if r["kind"] == "error" and "example" in r
                 and presets[r["example"]["preset"]]["applies_to"] == kind]
    with b2.popover("Break a rule", icon=":material/rule:"):
        st.caption("Load an example that E2A refuses, to see how the builder and the code respond.")
        rule = st.selectbox("Rule", breakable, format_func=lambda r: f"{r['id']}: {r['message']}",
                            key=f"cb_break{st.session_state.cb_gen}")
        if st.button("Load the example", key="cb_break_go"):
            base = presets[rule["example"]["preset"]]
            _load(base["id"], cs.apply_example(base["data"], rule["example"]),
                  note=f"Loaded **{base['title']}**, changed to break rule `{rule['id']}`.")
            st.rerun()

st.session_state.cb_data = data
problems = cs.check(kind, data)

with out_col:
    errors = [p for p in problems if p["kind"] == "error"]
    if errors:
        st.error(f"{len(errors)} problem{'s' if len(errors) > 1 else ''}: E2A would refuse this.")
    elif problems:
        st.warning("E2A accepts this, with the notes below.")
    else:
        st.success("Valid: E2A accepts this, with no warnings.")
    for p in problems:
        by = cs.rules()[p["rule"]].get("enforced_by")
        st.markdown(f"- :{KIND_COLOR[p['kind']]}-badge[{p['kind']}] `{p['path']}`: {p['message']} "
                    f"(`{p['rule']}`{f' · {by}' if by else ''})")

    text = json.dumps(data, indent=2)
    st.markdown("**" + ("Profile" if kind == "profile" else "Config dict") + "**")
    st.code(text, language="json", height=380)
    if kind == "profile":
        names = sorted({m.group(1) for v in (data.get("config") or {}).values() if isinstance(v, str)
                        for m in re.finditer(r"\$\{([A-Z0-9_]+)", v)})
        st.markdown("**Environment variables it reads:** " + (", ".join(f"`{n}`" for n in names) or "none"))
        st.caption(f"Use it with `E2A_PROVIDER_PROFILE={data.get('name') or '<name>'}` and the file in a profiles "
                   "folder of a registered provider package, or load it by path.")
    else:
        lines = cs.env_lines({k: v for k, v in data.items() if k != "scopes"})
        st.markdown("**The same settings as environment variables**")
        st.code("\n".join(lines) or "# none of these settings has an environment variable", language="bash")
        st.caption("Scopes and objects have no environment variable: they live in the config dict.")
    with st.expander("How E2A resolves a value"):
        st.markdown("\n".join(f"{i}. {step}" for i, step in enumerate(cs.document()["resolution_order"], 1)))
    st.download_button("Download " + ("profile" if kind == "profile" else "config") + ".json", text,
                       file_name=f"{data.get('name') or 'profile'}.json" if kind == "profile" else "config.json",
                       mime="application/json", icon=":material/download:")
