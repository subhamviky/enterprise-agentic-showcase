"""The configuration builder: the schema copy is the pinned one, the reader agrees with it."""
import hashlib
import json
from pathlib import Path

import pytest

from showcase import config_schema as cs

ROOT = Path(__file__).resolve().parents[1]
PRESETS = [p["id"] for p in cs.presets()]
ERROR_RULES = [r for r in cs.document()["rules"] if r["kind"] == "error"]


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
