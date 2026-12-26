"""The Request builder's "Continue a project" mode: the reader agrees with the schema's own facts.

A2C's smoke_test_request_schema proves the same facts against A2C's code: each command scenario is
accepted, and each command rule's example refused, by the command's own argument checks.
"""
from pathlib import Path

import pytest

from showcase import request_schema as rs

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = [s["id"] for s in rs.command_scenarios()]
ERROR_RULES = [r for r in rs.command_rules() if r["kind"] == "error"]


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
