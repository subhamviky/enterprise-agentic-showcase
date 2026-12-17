"""Tests for the E2A & A2C Developer Studio page."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
STUDIO = ROOT / "showcase" / "views" / "developer_studio.py"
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


def test_studio_page_renders_without_error():
    at = AppTest.from_file(str(STUDIO), default_timeout=30).run()
    assert not at.exception, at.exception
    assert at.title[0].value == "E2A & A2C Developer Studio"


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


def test_studio_navigation_from_app():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception, at.exception
    at.switch_page("showcase/views/developer_studio.py").run()
    assert not at.exception, at.exception
    assert any("E2A & A2C Developer Studio" in t.value for t in at.title)


def test_studio_view_radio_defaults_to_tour():
    at = AppTest.from_file(str(STUDIO), default_timeout=30).run()
    assert not at.exception
    assert at.radio
    text = " ".join(m.value for m in at.markdown)
    assert "enterprise problem" in text.lower() or "framework family" in text.lower()


def test_studio_patterns_and_build_views():
    at = AppTest.from_file(str(STUDIO), default_timeout=30).run()
    assert not at.exception
    if at.radio:
        at.radio[0].set_value("patterns").run()
        assert not at.exception, at.exception
        at.radio[0].set_value("build").run()
        assert not at.exception, at.exception
        text = " ".join(m.value for m in at.markdown) + " ".join(c.value for c in at.code)
        assert "image-py-service" in text or "e2a_inherited" in text


def test_existing_pages_still_render():
    for page in ("workflows", "agentic", "governance", "frameworks"):
        at = AppTest.from_file(str(ROOT / "showcase" / "views" / f"{page}.py"), default_timeout=30).run()
        assert not at.exception, (page, at.exception)


def test_requirements_still_streamlit_only():
    assert (ROOT / "requirements.txt").read_text().strip() == "streamlit>=1.40"


def test_no_framework_imports_in_studio_module():
    src = STUDIO.read_text(encoding="utf-8")
    for forbidden in ("import e2a", "from e2a", "import a2c", "from a2c", "langchain", "openai"):
        assert forbidden not in src
