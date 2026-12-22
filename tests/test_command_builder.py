"""The Request builder's "Continue a project" mode: the reader agrees with the schema's own facts, and the page behaves.

A2C's smoke_test_request_schema proves the same facts against A2C's code: each command scenario is
accepted, and each command rule's example refused, by the command's own argument checks.
"""
import ast
import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from showcase import request_schema as rs

ROOT = Path(__file__).resolve().parents[1]
PAGE = str(ROOT / "showcase" / "views" / "request_builder.py")
SCENARIOS = [s["id"] for s in rs.command_scenarios()]
ERROR_RULES = [r for r in rs.command_rules() if r["kind"] == "error"]


def page(scenario=None):
    at = AppTest.from_file(PAGE, default_timeout=30)
    at.query_params["command"] = scenario or SCENARIOS[0]
    return at.run()


def text(at):
    return " ".join([m.value for m in at.markdown] + [c.value for c in at.caption] + [e.value for e in at.error]
                    + [s.value for s in at.success] + [i.value for i in at.info])


def line_shown(at):
    return next(c.value for c in at.code if c.language == "bash")


def options_shown(at):
    return json.loads(next(c.value for c in at.code if c.language == "json"))


# ---------------------------------------------------------------------------- the reader
def test_the_schema_describes_the_continuing_commands():
    assert rs.document()["schema_version"] == "1.1"
    assert set(rs.commands()) == {"aidlc-build", "aidlc-change", "aidlc-session", "aidlc-verify",
                                  "aidlc-provenance report", "aidlc-provenance mark"}
    assert {s["command"] for s in rs.command_scenarios()} == set(rs.commands())


@pytest.mark.parametrize("sid", SCENARIOS)
def test_every_command_scenario_is_valid(sid):
    sc = rs.command_scenario(sid)
    assert rs.validate_command(sc["command"], sc["options"]) == []
    assert rs.command_line(sc["command"], sc["options"]).startswith(sc["command"])


@pytest.mark.parametrize("rule", ERROR_RULES, ids=[r["id"] for r in ERROR_RULES])
def test_every_command_rule_refuses_its_example(rule):
    sc = rs.command_scenario(rule["example"]["scenario"])
    bad = rs.apply_command_example(sc["options"], rule["example"])
    assert rule["id"] in [e["rule"] for e in rs.validate_command(sc["command"], bad)]


def test_command_lines_follow_the_parser_order_and_quote_for_the_shell():
    line = rs.command_line("aidlc-change", {"yes": True, "prompt": "it's $HOME", "project": "svc"})
    assert line == "aidlc-change --project svc --prompt 'it'\"'\"'s $HOME' --yes"
    assert rs.command_line("aidlc-session", {"repository": ".", "allow": ["a.py", "b.py"]}) == \
        "aidlc-session . --allow a.py --allow b.py"


def test_unknown_options_and_bad_choices_are_reported():
    rules = [e["rule"] for e in rs.validate_command("aidlc-change", {"project": "p", "prompt": "x", "kind": "big",
                                                                     "colour": "red"})]
    assert "enum" in rules and "unknown" in rules


def test_the_mode_imports_no_framework_code():
    allowed = {"__future__", "copy", "json", "streamlit", "showcase"}
    tree = ast.parse((ROOT / "showcase" / "command_form.py").read_text(encoding="utf-8"))
    names = {(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    names |= {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    assert names <= allowed, names - allowed


# ---------------------------------------------------------------------------- the page
@pytest.mark.parametrize("sid", SCENARIOS)
def test_each_command_scenario_renders_valid_with_its_command_line(sid):
    at = page(sid)
    assert not at.exception, at.exception
    assert at.success and "Valid" in at.success[0].value, [e.value for e in at.error]
    sc = rs.command_scenario(sid)
    assert options_shown(at) == sc["options"]
    assert line_shown(at) == rs.command_line(sc["command"], sc["options"])
    assert at.get("download_button")


def test_the_request_mode_is_still_the_default():
    at = AppTest.from_file(PAGE, default_timeout=30).run()
    assert not at.exception, at.exception
    assert any(c.language == "json" and "context" in c.value for c in at.code)
    assert not any(c.language == "bash" and c.value.startswith("aidlc-change") for c in at.code)


def test_a_reviewed_plan_hides_the_options_it_fixes():
    at = page("change-feature")
    assert any(s.label == "--kind" for s in at.selectbox)
    plan = next(t for t in at.text_input if t.label == "--reviewed-plan")
    plan.set_value("review/plan.json").run()
    assert not at.exception, at.exception
    assert not any(s.label == "--kind" for s in at.selectbox)       # the reviewed plan fixes the kind
    assert "kind" not in options_shown(at)
    assert "change.reviewed_digest" in text(at) and at.error          # and it needs its digest


def test_turning_off_commit_refuses_signoff():
    at = page("build-create")
    next(t for t in at.toggle if t.label == "--commit").set_value(False).run()
    assert not at.exception, at.exception
    assert "build.signoff_needs_commit" in text(at) and at.error
    assert "--commit" not in line_shown(at)


def test_break_a_rule_loads_its_example():
    at = page("session-read-only")
    rule = next(r for r in ERROR_RULES if r["id"] == "session.allow_change")
    at.selectbox(key=next(s.key for s in at.selectbox if s.label == "Rule")).set_value(rule).run()
    at.button(key="cm_break_go").click().run()
    assert not at.exception, at.exception
    assert "session.allow_change" in text(at) and at.error
    assert "orders-service:42" in line_shown(at)


def test_switching_command_loads_its_first_scenario():
    at = page("build-create")
    at.radio[0].set_value("aidlc-verify").run()
    assert not at.exception, at.exception
    assert line_shown(at) == rs.command_line("aidlc-verify", rs.command_scenario("verify-pr")["options"])
