"""The API request builder: the copies are the pinned files, the reader agrees with them."""
import hashlib
from pathlib import Path

import pytest

from showcase import api_schema as api

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = [(s["id"], e["id"]) for s in api.services() for e in api.examples(s["id"])]


# ---------------------------------------------------------------------------- the copies and the reader
def test_the_copies_are_the_pinned_files():
    assert {s["id"] for s in api.services()} == {"o2c", "reconciliation", "settlement", "genai"}
    for s in api.services():
        assert len(s["commit"]) == 40
        for name, f in s["files"].items():
            data = (api.DATA / s["id"] / name).read_bytes()
            assert hashlib.sha256(data).hexdigest() == f["sha256"], (s["id"], name)
            assert s["commit"] in f["url"] and f["path"].endswith(f"/api/{name}")


@pytest.mark.parametrize("sid,eid", EXAMPLES, ids=[f"{s}:{e}" for s, e in EXAMPLES])
def test_every_example_is_valid_for_its_operation(sid, eid):
    ex = next(e for e in api.examples(sid) if e["id"] == eid)
    assert api.validate(sid, ex["operation"], api.request_of(ex)) == []


def test_every_operation_with_a_body_has_an_example():
    for s in api.services():
        with_body = {o["key"] for o in api.operations(s["id"]) if api.body_schema(s["id"], o["key"]) is not None}
        assert with_body <= {e["operation"] for e in api.examples(s["id"])}, s["id"]


def test_the_validator_catches_what_the_services_refuse():
    def rules(sid, key, request):
        return {(e["path"], e["message"].split(" ")[0]) for e in api.validate(sid, key, request)}
    bad = rules("settlement", "POST /api/v1/settlements",
                {"headers": {"X-Tenant-Id": "acme"},
                 "body": {"payerAccount": "", "payeeAccount": "B", "amount": 1.234, "currency": "eur"}})
    assert {("header Idempotency-Key", "required"), ("body.payerAccount", "required"),
            ("body.amount", "at"), ("body.currency", "must")} <= bad
    bad = rules("reconciliation", "POST /api/v1/statements", {"body": [{"line_id": "L", "value_date": "2026-13-01"}]})
    assert ("body[0].value_date", "not") in bad and ("body[0].currency", "required") in bad
    bad = rules("settlement", "POST /api/v1/settlements/{id}/adjustments",
                {"path": {"id": "not-a-uuid"}, "headers": {"X-Tenant-Id": "a", "Idempotency-Key": "k"},
                 "body": {"type": "LOSS", "amount": 1, "reason": "r", "reference": "x"}})
    assert ("path id", "not") in bad and ("body.type", "one") in bad
    bad = rules("genai", "POST /api/v1/conversations/{conversation_id}/turns",
                {"path": {"conversation_id": "0f1e2d3c-4b5a-4968-8776-655443322110"},
                 "body": {"turn_id": "6a5b4c3d-2e1f-4a0b-9c8d-7e6f5a4b3c2d", "expected_version": -1, "text": "x",
                          "tenant": "other"}})
    assert ("body.expected_version", "at") in bad and ("body.tenant", "not") in bad
    assert ("body", "required") in rules("o2c", "POST /api/v1/assistant", {})


def test_the_adaptive_operations_come_from_the_adaptive_document():
    adaptive = [o for o in api.operations("genai") if o["document"] == "adaptive"]
    assert {o["path"] for o in adaptive} == {"/api/v1/conversations", "/api/v1/conversations/{conversation_id}/turns"}


def test_curl_quotes_for_the_shell_and_keeps_base_url_a_variable():
    ex = next(e for e in api.examples("o2c") if e["id"] == "place-order")
    command = api.curl("o2c", ex["operation"], api.request_of(ex))
    assert command.startswith('curl -X POST "$BASE_URL/api/v1/assistant"')
    assert "-H 'x-tenant-id: acme'" in command
    assert "-d '{\"text\": \"Order 3 units of SKU-100 for customer CUST-ACME\"}'" in command
