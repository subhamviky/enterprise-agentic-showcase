"""The recordings, the shared facts of showcase/content.py and the statement matching."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_recordings_exactly_one_posting_and_no_identifiers():
    a = json.loads((ROOT / "data/recordings/assistant_standins.json").read_text())
    assert sum(i["new_postings"] for i in a["items"]) == 1
    assert all(i["writes"] == 0 for i in a["items"] if i["id"] != "approve")
    text = "".join(p.read_text() for p in (ROOT / "data/recordings").glob("*.json"))
    for forbidden in ("iam.gserviceaccount", "finance-ai-landscape", "Bearer ", "projects/"):
        assert forbidden not in text


def test_matching_classification_and_csv_validation():
    from decimal import Decimal
    from showcase.matching import MAX_ROWS, classify, parse_csv, sample_csv
    out = {r["bank_line"]: r["outcome"] for r in classify(parse_csv(sample_csv()), Decimal("250"))}
    assert out["L-2001"] == "MATCHED"
    assert "write-off can be proposed" in out["L-2002"]
    assert "above the limit" in out["L-2003"]
    assert "stays an exception" in out["L-2004"]
    over = classify([dict(bank_line="X", bank_amount="10", settlement="S", settlement_amount="9")], Decimal("5"))
    assert "stays an exception" in over[0]["outcome"]
    bad = classify([dict(bank_line="X", bank_amount="abc", settlement="S", settlement_amount="9")], Decimal("5"))
    assert "Cannot read" in bad[0]["outcome"]
    with pytest.raises(ValueError):
        parse_csv("a,b\n1,2\n")
    with pytest.raises(ValueError):
        parse_csv("bank_line,bank_amount,settlement,settlement_amount\n" + "x,1,y,1\n" * (MAX_ROWS + 1))


def test_every_framework_doc_link_points_at_a_file_in_the_ecosystem():
    from showcase.content import FRAMEWORKS
    assert all(p.startswith(("e2a-framework", "e2a-orchestration", "a2c-framework", "e2a-managed-providers",
                             "capability-oriented-dsa"))
               for f in FRAMEWORKS for _, p in f["docs"])


def test_short_ids_are_readable_and_distinct():
    from showcase.format import full_ids, short_ids
    t = "settlement 5e0c3b8a-1f2d-4c6e-9a7b-000000000002 and 5e0c3b8a-1f2d-4c6e-9a7b-000000000003 [x:5e0c3b8a-1f2d-4c6e-9a7b-000000000002]"
    out = short_ids(t)
    assert "5e0c3b8a…0002" in out and "5e0c3b8a…0003" in out and "-4c6e-" not in out
    assert full_ids(t) == ["5e0c3b8a-1f2d-4c6e-9a7b-000000000002", "5e0c3b8a-1f2d-4c6e-9a7b-000000000003"]
    assert short_ids("no ids here, ORD-3H8D2L5N7P, L-1001") == "no ids here, ORD-3H8D2L5N7P, L-1001"


def test_takeaways_match_the_recordings():
    from showcase.content import TAKEAWAYS
    from showcase.store import interaction
    for item_id, (_, tokens) in TAKEAWAYS.items():
        rec = interaction(item_id)
        text = (rec["response"] or {}).get("answer", "") + str(rec["response"] and rec["response"].get("proposal", ""))
        for token in tokens:
            assert token in text, (item_id, token)


def test_adaptive_recording_is_sanitized():
    import re

    path = ROOT / "data/recordings/adaptive_conversation.json"
    content = path.read_text()
    trace = json.loads(content)
    assert trace["mode"] == "recorded offline simulation"
    assert not re.search(r"\b(?:L-\d+|ACC-\d+|[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})\b", content)
    assert [step["ledger_postings"] for step in trace["turns"]] == [0, 0, 0, 0, 1, 1]
    assert trace["turns"][-1]["readback"] is True
    assert all(set(step) <= {"label", "status", "sources", "ledger_postings", "readback", "adjustment"}
               for step in trace["turns"])


def test_engineering_replay_is_sanitized_and_read_only():
    import re

    path = ROOT / "data/recordings/engineering_aidlc.json"
    raw = path.read_text(encoding="utf-8")
    recording = json.loads(raw)
    assert set(recording) == {"mode", "a2c_commit", "steps"}
    assert recording["mode"] == "recorded offline simulation"
    fields = {"label", "mode", "model_calls", "current_fee", "verified", "draft_version",
              "stale_context_rejected", "corrections", "checks", "committed", "conversation_version",
              "capability_id", "capability_version"}
    assert all(set(row) <= fields for row in recording["steps"])
    assert not re.search(r"chg-[a-f0-9]{8}|/tmp/|@|BEGIN PRIVATE KEY", raw)
    assert {row["mode"] for row in recording["steps"]} == {
        "deterministic", "adaptive", "operator", "governed workflow"}
    assert len(recording["steps"]) == 9
    for row in recording["steps"]:
        if row["mode"] == "adaptive":
            assert (row["capability_id"], row["capability_version"], row["model_calls"]) == (
                "engineering.read_source", 1, 2)
    assert recording["steps"][5]["corrections"] == 1
    assert recording["steps"][6]["committed"] is True
    assert recording["steps"][7]["conversation_version"] == 3


def test_every_framework_card_links_a_design_document():
    from showcase.content import FRAMEWORKS
    names = [f["name"] for f in FRAMEWORKS]
    assert "e2a-orchestration" in names
    for f in FRAMEWORKS:
        assert any("/docs/" in p for _, p in f["docs"]), f["name"]


POSITIONING = "Leading the agent creation for the core charges modules of an enterprise charges and settlement platform."
NEXT_LAYER = "Agentic AI is the next consumption layer after native UI and APIs."


def test_positioning_matches_the_profile_wording():
    from showcase.content import POSITIONING as STATEMENT, PROFESSIONAL_AGENTIC_AI_WORK
    assert PROFESSIONAL_AGENTIC_AI_WORK == POSITIONING
    assert STATEMENT.startswith(NEXT_LAYER) and "transactional and ledger consistency" in STATEMENT


def test_every_role_path_names_a_page_of_the_website():
    from showcase.content import ROLE_PATHS
    from tools.website.pages import BY_SLUG
    assert len(ROLE_PATHS) == 3
    for path in ROLE_PATHS:
        assert {path["page"], *(slug for slug, _ in [path["also"], *path.get("more", [])])} <= set(BY_SLUG)
