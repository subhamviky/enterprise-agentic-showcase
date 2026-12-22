"""The request builder: the schema copy is the pinned one, the reader agrees with it, and the page behaves."""
import ast
import hashlib
import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from showcase import request_schema as rs

ROOT = Path(__file__).resolve().parents[1]
PAGE = str(ROOT / "showcase" / "views" / "request_builder.py")
SCENARIOS = [s["id"] for s in rs.scenarios()]
ERROR_RULES = [r for r in rs.rules() if r["kind"] == "error"]


def page(scenario=None):
    at = AppTest.from_file(PAGE, default_timeout=30)
    if scenario:
        at.query_params["scenario"] = scenario
    return at.run()


def text(at):
    return " ".join([m.value for m in at.markdown] + [c.value for c in at.caption] + [e.value for e in at.error]
                    + [s.value for s in at.success] + [i.value for i in at.info])


def request_shown(at):
    return json.loads(next(c.value for c in at.code if c.language == "json"))


# ---------------------------------------------------------------------------- the copy and the reader
def test_the_copy_is_the_pinned_file():
    pin = rs.source()
    data = (rs.DATA / "a2c-request.schema.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == pin["sha256"]
    assert pin["commit"] in pin["url"] and len(pin["commit"]) == 40


@pytest.mark.parametrize("sid", SCENARIOS)
def test_every_scenario_is_valid_also_after_derivation(sid):
    sc = rs.scenario(sid)
    assert rs.validate(sc["request"], sc["entry"]) == []
    derived, _ = rs.derive(sc["request"], sc["entry"])
    assert rs.validate(derived, sc["entry"]) == []


@pytest.mark.parametrize("rule", ERROR_RULES, ids=[r["id"] for r in ERROR_RULES])
def test_every_error_rule_refuses_its_example(rule):
    sc = rs.scenario(rule["example"]["scenario"])
    bad = rs.apply_example(sc["request"], rule["example"])
    assert rule["id"] in [e["rule"] for e in rs.validate(bad, sc["entry"])]


def test_the_reader_and_page_import_no_framework_code():
    allowed = {"__future__", "copy", "json", "re", "functools", "pathlib", "typing", "streamlit", "showcase"}
    for f in ("showcase/request_schema.py", "showcase/views/request_builder.py"):
        tree = ast.parse((ROOT / f).read_text(encoding="utf-8"))
        names = {(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        names |= {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        assert names <= allowed, (f, names - allowed)


def test_the_always_added_nfrs_are_read_from_the_schema():
    assert rs.always_added_nfrs()[:2] == ["Idempotency", "Observability"] and len(rs.always_added_nfrs()) == 6


# ---------------------------------------------------------------------------- the page
@pytest.mark.parametrize("sid", SCENARIOS)
def test_each_scenario_renders_valid_and_shows_its_request(sid):
    at = page(sid)
    assert not at.exception, at.exception
    assert at.title[0].value == "Request builder"
    assert at.success and "Valid" in at.success[0].value, [e.value for e in at.error]
    sc = rs.scenario(sid)
    expected, _ = rs.derive(sc["request"], sc["entry"])
    assert request_shown(at) == expected
    assert any(sc["entry"] in c.value or rs.entries()[sc["entry"]]["command"] == c.value for c in at.code)
    assert at.get("download_button")


def test_nothing_runs_and_the_pin_is_stated():
    at = page()
    words = text(at)
    assert "Nothing runs" in " ".join(words.split()) or "Nothing runs" in at.markdown[1].value + " ".join(
        m.value for m in at.markdown)
    assert rs.source()["commit"][:7] in words


def test_java_hides_python_fields_and_narrows_project_type():
    at = page("p0-python")
    assert any(t.label.startswith("Python package") for t in at.text_input)
    runtime = next(s for s in at.selectbox if s.label.startswith("Runtime"))
    runtime.set_value("java").run()
    assert not at.exception, at.exception
    assert not any(t.label.startswith("Python package") for t in at.text_input)
    assert any(t.label.startswith("Maven group id") for t in at.text_input)
    project_type = next(s for s in at.selectbox if s.label.startswith("Project type"))
    assert list(project_type.options) == ["spring_boot"]
    assert "package_name" not in request_shown(at)
    assert any("p0.java_coordinates" in e.value or "p0.java_build_tool" in e.value for e in at.markdown)


def test_aidlc_locks_the_derived_fields():
    at = page("aidlc-python")
    locked = {t.label: t.value for t in at.text_input if t.disabled}
    assert locked.get("Runtime 🔒") == "python"
    assert locked.get("Cloud platform 🔒") == "gcp"
    assert "Output folder 🔒" in locked
    shown = request_shown(at)
    assert shown["harness"]["runtime"] == "python" and shown["context"]["platform"] == "gcp"


def test_turning_a2c_off_hides_delivery_and_stays_valid():
    at = page("aidlc-python")
    toggle = next(t for t in at.toggle if t.label.startswith("Run A2C"))
    toggle.set_value(False).run()
    assert not at.exception, at.exception
    assert at.success and not at.error                       # A2C v1.11.1: aidlc-build runs without A2C
    assert request_shown(at)["a2c_sdlc"] == {"enabled": False}   # delivery fields hide, and leave the request
    assert not any(s.label.startswith("Target cloud") for s in at.selectbox)


def test_the_a2c_off_scenario_shows_phase_b_skipped():
    at = page("aidlc-without-a2c")
    assert not at.exception, at.exception
    assert any("Phase B" in m.value and "skipped" in m.value for m in at.markdown)


def test_break_a_rule_loads_its_example():
    at = page("aidlc-java")
    rule = next(r for r in ERROR_RULES if r["id"] == "aidlc.java_stages")
    at.selectbox(key=next(s.key for s in at.selectbox if s.label == "Rule")).set_value(rule).run()
    at.button(key="rb_break_go").click().run()
    assert not at.exception, at.exception
    assert "aidlc.java_stages" in text(at) and at.error
    stages = next(m for m in at.multiselect if m.label.startswith("Governance stages"))
    assert "redaction" in stages.value                     # kept, so the problem shows, not silently dropped


def test_invalid_json_keeps_the_last_valid_value():
    at = page("aidlc-python")
    agents = next(t for t in at.text_area if t.label.startswith("Agents"))
    agents.set_value("[{oops").run()
    assert not at.exception, at.exception
    assert "is not valid JSON" in text(at)
    assert len(request_shown(at)["harness"]["agents"]) == 3


def test_switching_entry_loads_its_first_scenario():
    at = page("aidlc-python")
    at.radio[0].set_value("p0-bootstrap").run()
    assert not at.exception, at.exception
    assert request_shown(at) == rs.derive(rs.scenario("p0-python")["request"], "p0-bootstrap")[0]
