"""The request builder: the schema copy is the pinned one, the reader agrees with it."""
import hashlib
import json
from pathlib import Path

import pytest

from showcase import request_schema as rs

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = [s["id"] for s in rs.scenarios()]
ERROR_RULES = [r for r in rs.rules() if r["kind"] == "error"]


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


def test_the_always_added_nfrs_are_read_from_the_schema():
    assert rs.always_added_nfrs()[:2] == ["Idempotency", "Observability"] and len(rs.always_added_nfrs()) == 6
