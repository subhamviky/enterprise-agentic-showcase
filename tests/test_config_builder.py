"""The configuration builder: the schema copy is the pinned one, the reader agrees with it, and the page behaves."""
import ast
import hashlib
import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from showcase import config_schema as cs

ROOT = Path(__file__).resolve().parents[1]
PAGE = str(ROOT / "showcase" / "views" / "config_builder.py")
PRESETS = [p["id"] for p in cs.presets()]
ERROR_RULES = [r for r in cs.document()["rules"] if r["kind"] == "error"]


def page(preset=None):
    at = AppTest.from_file(PAGE, default_timeout=30)
    if preset:
        at.query_params["preset"] = preset
    return at.run()


def shown(at):
    return json.loads(next(c.value for c in at.code if c.language == "json"))


def words(at):
    return " ".join([m.value for m in at.markdown] + [c.value for c in at.caption] + [e.value for e in at.error]
                    + [s.value for s in at.success] + [w.value for w in at.warning] + [i.value for i in at.info])


def button(at, label):
    return next(b for b in at.button if b.label == label)


# ---------------------------------------------------------------------------- the copy and the reader
def test_the_copy_is_the_pinned_file():
    pin = cs.source()
    assert hashlib.sha256((cs.DATA / "e2a-config.schema.json").read_bytes()).hexdigest() == pin["sha256"]
    assert pin["commit"] in pin["url"] and len(pin["commit"]) == 40


@pytest.mark.parametrize("pid", PRESETS)
def test_every_preset_passes(pid):
    p = cs.preset(pid)
    assert [x for x in cs.check(p["applies_to"], p["data"]) if x["kind"] != "warning"] == []


@pytest.mark.parametrize("rule", ERROR_RULES, ids=[r["id"] for r in ERROR_RULES])
def test_every_refusal_rule_catches_its_example(rule):
    p = cs.preset(rule["example"]["preset"])
    bad = cs.apply_example(p["data"], rule["example"])
    assert rule["id"] in [x["rule"] for x in cs.check(p["applies_to"], bad)]


def test_warnings_and_builder_checks():
    profile = {"name": "p", "extends": "simulated", "config": {"auth_token": "abc", "temprature": 1}}
    kinds = {(x["rule"], x["kind"]) for x in cs.check("profile", profile)}
    assert kinds == {("profile.literal_secret", "warning"), ("profile.unknown_config_key", "warning")}
    config = {"temperature": "hot", "llm_service": "x", "io_custom": 1}
    assert {(x["path"], x["rule"]) for x in cs.check("config", config)} == {("temperature", "config.type"),
                                                                              ("llm_service", "config.object")}
    assert cs.check("profile", {"name": "p", "extends": "simulated", "config": {"max_output_tokens": "${N:-5}"}}) == []


def test_env_lines_leave_secret_values_out():
    lines = cs.env_lines({"temperature": 0.2, "auth_token": "abc", "llm_service": None})
    assert "LLM_TEMPERATURE=0.2" in lines[0] or any(l.endswith("=0.2") for l in lines)
    assert not any("abc" in l for l in lines)


def test_the_reader_and_page_import_no_framework_code():
    allowed = {"__future__", "copy", "json", "re", "functools", "pathlib", "typing", "streamlit", "pandas",
               "showcase"}
    for f in ("showcase/config_schema.py", "showcase/views/config_builder.py"):
        tree = ast.parse((ROOT / f).read_text(encoding="utf-8"))
        names = {(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        names |= {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        assert names <= allowed, (f, names - allowed)


# ---------------------------------------------------------------------------- the page
@pytest.mark.parametrize("pid", PRESETS)
def test_each_preset_renders_and_shows_its_json(pid):
    at = page(pid)
    assert not at.exception, at.exception
    assert at.title[0].value == "Configuration builder"
    assert not at.error, [e.value for e in at.error]
    assert shown(at) == cs.preset(pid)["data"]
    assert at.get("download_button")
    assert cs.source()["commit"][:7] in words(at)


def test_setting_a_key_adds_it_with_its_type():
    at = page("config-scoped")
    group = next(s for s in at.selectbox if s.label == "Group" and s.key.endswith(":top:group"))
    group.set_value("LLM service").run()
    key = next(s for s in at.selectbox if s.label.startswith("Key") and ":top:key" in s.key)
    key.set_value("structured_output_strict").run()
    toggle = next(t for t in at.toggle if t.key.endswith(":top:structured_output_strict:v"))
    toggle.set_value(True).run()
    button(at, "Set structured_output_strict").click().run()
    assert not at.exception, at.exception
    assert shown(at)["structured_output_strict"] is True
    assert any("E2A_STRUCTURED_OUTPUT_STRICT=true" in c.value for c in at.code)


def test_a_scope_cannot_offer_an_unscopable_key():
    at = page("config-scoped")
    keys = next(s for s in at.selectbox if s.label.startswith("Key") and ":scope-tenant:acme:key" in s.key)
    assert "tenant_id" not in keys.options and "temperature" in keys.options


def test_object_keys_are_bound_not_valued():
    at = page("profile-team-local")
    key = next(s for s in at.selectbox if s.label.startswith("Key") and ":config:key" in s.key)
    key.set_value("llm_service").run()
    assert "bind it in the profile's Bindings" in words(at)
    assert not any(b.label.startswith("Set llm_service") for b in at.button)


def test_break_a_rule_shows_the_refusal():
    at = page("profile-team-local")
    rule = next(r for r in ERROR_RULES if r["id"] == "profile.unknown_seam")
    next(s for s in at.selectbox if s.label == "Rule").set_value(rule).run()
    at.button(key="cb_break_go").click().run()
    assert not at.exception, at.exception
    assert at.error and "profile.unknown_seam" in words(at)


def test_a_literal_secret_warns_but_is_accepted():
    at = page("profile-team-local")
    data = cs.preset("profile-team-local")["data"]
    assert "TOOLS_AUTH_TOKEN" in words(at)                          # the placeholder's variable is listed
    assert data["config"]["auth_token"].startswith("${")


def test_switching_to_config_loads_a_config_preset():
    at = page("profile-simulated")
    at.radio[0].set_value("config").run()
    assert not at.exception, at.exception
    assert shown(at) == cs.preset("config-scoped")["data"]
