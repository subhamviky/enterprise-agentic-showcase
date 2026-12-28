"""The data behind the Agent Framework Studio page."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "studio"

REQUIRED_ENTRY_KEYS = {
    "id", "title", "family", "plain_purpose", "use_when", "avoid_when",
    "package", "symbol", "relationship", "source", "evidence_kind",
    "evidence_refs", "limitations",
}

ORCH_SYMBOLS = {
    "AdaptiveEvidenceAgent", "GovernedChatModel", "RetrievalTool",
    "LogicalRead", "Dispatcher",
}


def test_studio_pins_and_catalog_exist_and_parse():
    import json
    pins = json.loads((DATA / "studio_pins.json").read_text(encoding="utf-8"))
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    assert pins["e2a_framework"].get("tag")
    assert pins["a2c_framework"].get("tag")
    assert pins["e2a_orchestration"].get("version")
    assert pins["e2a_framework"].get("commit")
    assert pins["a2c_framework"].get("commit")
    assert pins["e2a_orchestration"].get("commit")
    assert pins.get("e2a_managed_providers", {}).get("evidence") == "source-inspected"
    assert "jointly_tested_with" in pins.get("e2a_managed_providers", {})
    assert "groups" in catalog and len(catalog["groups"]) >= 5
    symbols = {e["symbol"] for g in catalog["groups"] for e in g["entries"]}
    assert "BaseAgent" in symbols
    assert ORCH_SYMBOLS <= symbols
    omitted = {o["candidate"] for o in catalog.get("intentionally_omitted", [])}
    assert not (ORCH_SYMBOLS & omitted)


def test_catalog_entry_schema_integrity():
    import json
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    for group in catalog["groups"]:
        assert "id" in group and "title" in group
        assert group.get("entries"), f"group {group.get('id')} has no entries"
        for entry in group["entries"]:
            missing = REQUIRED_ENTRY_KEYS - set(entry.keys())
            assert not missing, f"{entry.get('id')}: missing {missing}"
            src = entry["source"]
            assert isinstance(src, dict) and src.get("repo") and src.get("path") and src.get("ref")
            assert entry.get("category")
            assert entry["evidence_kind"]


def test_orchestration_symbols_owning_repo():
    import json
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    by_symbol = {e["symbol"]: e for g in catalog["groups"] for e in g["entries"]}
    for sym in ORCH_SYMBOLS:
        entry = by_symbol[sym]
        assert entry["source"]["repo"] == "e2a-orchestration"


def test_patterns_fixture_has_five():
    import json
    data = json.loads((DATA / "patterns.json").read_text(encoding="utf-8"))
    ids = [p["id"] for p in data["patterns"]]
    assert ids == ["llm-only", "deterministic", "adaptive", "specialist", "governed-workflow"]
    required = {
        "business_requirement", "why_pattern", "entry_point", "reusable_capabilities",
        "relationships", "application_owns", "controls", "not_used", "source_refs", "evidence_kind",
    }
    for p in data["patterns"]:
        assert required <= set(p.keys()), p["id"]


def test_build_fixture_provenance():
    import json
    fixture = json.loads((DATA / "build_fixture.json").read_text(encoding="utf-8"))
    assert fixture["request"]["harness"]["generator_type"] == "e2a_inherited"
    assert fixture["request"]["context"]["project_name"] == "image-py-service"
    assert "python-gcp-service.json" in fixture["provenance"]["request_source"]
    assert fixture["project_tree"]
    assert "class ImageAgent" in fixture["representative_class"]
    assert "Verified offline template run" in fixture["provenance"]["scaffold_note"]


def test_demonstrates_refs_and_evidence():
    import json
    from showcase.studio_evidence import ALLOWED
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    symbols = {e["symbol"] for g in catalog["groups"] for e in g["entries"]}
    demo = json.loads((DATA / "demonstrates.json").read_text(encoding="utf-8"))
    assert 4 <= len(demo["items"]) <= 6
    for item in demo["items"]:
        assert set(item["evidence_kind"]) <= ALLOWED
        if item.get("catalog_ref"):
            assert item["catalog_ref"] in symbols


def test_pattern_summaries_are_complete_sentences():
    import json
    data = json.loads((DATA / "patterns.json").read_text(encoding="utf-8"))
    for item in data["patterns"]:
        summary = item["summary"]
        assert len(summary) <= 100
        assert summary.endswith(".")


def test_evidence_atoms_are_allowlisted():
    import json
    from showcase.studio_evidence import ALLOWED
    for name in ("catalog.json", "patterns.json", "build_fixture.json", "demonstrates.json"):
        data = json.loads((DATA / name).read_text(encoding="utf-8"))
        blob = json.dumps(data)
        # walk evidence_kind values
        def walk(node):
            if isinstance(node, dict):
                if "evidence_kind" in node:
                    kinds = node["evidence_kind"]
                    kinds = kinds if isinstance(kinds, list) else [kinds]
                    assert set(kinds) <= ALLOWED, (name, kinds)
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)
        walk(data)


def test_catalog_docs_urls():
    import json
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    for group in catalog["groups"]:
        for entry in group["entries"]:
            assert entry["docs_url"].startswith("https://github.com/subhamviky/")


def test_build_transcript_shows_the_pytest_run_and_simulated_cost():
    text = (DATA / "build_verification.txt").read_text(encoding="utf-8")
    assert "previously 11 passed" not in text
    assert "python -m pytest -q tests/test_nfr_contract.py" in text
    assert "11 passed" in text
    assert "No live model was called." in text
    assert "not a provider charge" in text


def test_pattern_replay_links_keep_the_tab_query():
    import json
    data = json.loads((DATA / "patterns.json").read_text(encoding="utf-8"))
    by_id = {item["id"]: item for item in data["patterns"]}
    adaptive = by_id["adaptive"]["replay"]
    specialist = by_id["specialist"]["replay"]
    assert f"{adaptive['page']}?tab={adaptive['tab']}" == "/finance-assistant?tab=adaptive"
    assert f"{specialist['page']}?tab={specialist['tab']}" == "/finance-assistant?tab=engineering"


def test_immutable_github_links():
    from showcase.studio_evidence import github_url

    sha = "a" * 40
    base = "https://github.com/subhamviky/a2c-framework"
    assert github_url("a2c-framework") == base
    assert github_url("a2c-framework", "README.md", sha) == f"{base}/blob/{sha}/README.md"
    assert github_url("a2c-framework", "examples/requests", sha, directory=True) == f"{base}/tree/{sha}/examples/requests"
    for path, ref in [("", sha), ("README.md", "main"), ("README.md", None)]:
        with pytest.raises(ValueError):
            github_url("a2c-framework", path, ref)


def test_verifier_requires_ast_declarations_and_explicit_reexports():
    import ast
    from tools.verify_studio_sources import verify_declaration

    tree = ast.parse('''
from ai_dlc_pipeline import AIDLCPipelineOrchestrator
from elsewhere import Other as Renamed
class Bootstrap:
    async def execute(self): pass
# class Missing
def execute(): pass
''')
    verify_declaration(tree, "Bootstrap.execute")
    verify_declaration(tree, "AIDLCPipelineOrchestrator", imported_from="ai_dlc_pipeline")
    for symbol, imported_from in [("Missing", None), ("Bootstrap.missing", None),
                                  ("AIDLCPipelineOrchestrator", None), ("Other", "elsewhere")]:
        with pytest.raises(ValueError, match="missing declaration"):
            verify_declaration(tree, symbol, imported_from=imported_from)


def test_verifier_rejects_checkout_at_the_wrong_commit(monkeypatch):
    from tools import verify_studio_sources as verifier

    monkeypatch.setattr(verifier, "git", lambda *_: b"0000000000000000000000000000000000000000\n")
    with pytest.raises(ValueError, match="checkout is .* expected"):
        verifier.verify({repo: ROOT for repo in verifier.CHECKOUTS})


def test_current_reuse_is_separate_from_historical_studio_snapshot():
    import json
    current = json.loads((DATA / "current_reuse.json").read_text(encoding="utf-8"))
    historical = json.loads((DATA / "studio_pins.json").read_text(encoding="utf-8"))
    assert current["releases"]["e2a"] == "v1.27.0"
    assert current["releases"]["orchestration"] == "v0.6.0"
    assert current["releases"]["managed_providers"] == "v0.6.1"
    assert historical["generated_at"] == "2026-12-18"
    assert historical["e2a_framework"]["tag"] == "v1.17.0"
    assert {c["title"] for c in current["capabilities"]} == {
        "run_turn and approvals that end", "PagedIndex", "build_profile_llm", "Shared Gemini request builder", "Existing abstract-class lifecycles"
    }
