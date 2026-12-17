"""Tests for the E2A & A2C Developer Studio page."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
STUDIO = ROOT / "showcase" / "views" / "developer_studio.py"
DATA = ROOT / "data" / "studio"

REQUIRED_ENTRY_KEYS = {
    "id",
    "title",
    "family",
    "plain_purpose",
    "use_when",
    "avoid_when",
    "package",
    "symbol",
    "relationship",
    "source",
    "evidence_kind",
    "evidence_refs",
    "limitations",
}


def test_studio_page_renders_without_error():
    at = AppTest.from_file(str(STUDIO), default_timeout=30).run()
    assert not at.exception, at.exception
    assert at.title[0].value == "E2A & A2C Developer Studio"


def test_studio_pins_and_catalog_exist_and_parse():
    import json

    pins = json.loads((DATA / "studio_pins.json").read_text(encoding="utf-8"))
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    assert pins["e2a_framework"]["tag"] == "v1.17.0"
    assert pins["a2c_framework"]["tag"] == "v1.9.1"
    assert "groups" in catalog and len(catalog["groups"]) >= 4
    symbols = [e["symbol"] for g in catalog["groups"] for e in g["entries"]]
    assert "BaseAgent" in symbols
    assert "LLMOnlyAgent" in symbols
    assert "BaseWorkflow" in symbols
    # Omitted candidates must be documented, not silently claimed
    omitted = {o["candidate"] for o in catalog.get("intentionally_omitted", [])}
    assert "AdaptiveEvidenceAgent" in omitted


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
            assert entry["evidence_kind"] in {
                "source-inspected",
                "offline-test",
                "source-inspected + recorded offline simulation",
                "illustrative",
            }


def test_a2c_offline_request_fixture():
    import json

    path = DATA / "a2c_offline_request.json"
    assert path.is_file()
    fixture = json.loads(path.read_text(encoding="utf-8"))
    req = fixture["request"]
    assert req["tenant_id"] == "ci"
    assert req["harness"]["generator_type"] == "e2a_inherited"
    assert req["a2c_sdlc"]["enabled"] is True
    assert "Idempotency" in req["a2c_sdlc"]["mandatory_nfrs"]
    assert fixture.get("notes")


def test_studio_navigation_from_app():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception, at.exception
    at.switch_page("showcase/views/developer_studio.py").run()
    assert not at.exception, at.exception
    assert any("Developer Studio" in t.value for t in at.title)


def test_studio_view_radio_defaults_to_tour():
    at = AppTest.from_file(str(STUDIO), default_timeout=30).run()
    assert not at.exception
    assert at.radio
    text = " ".join(m.value for m in at.markdown)
    assert "read-only guided tour" in text.lower() or "guided tour" in text.lower()


def test_studio_build_view_loads_fixture():
    """Build view must surface the offline fixture content (not only inline strings)."""
    at = AppTest.from_file(str(STUDIO), default_timeout=30).run()
    assert not at.exception
    # Switch radio to build if present
    if at.radio:
        at.radio[0].set_value("build").run()
        assert not at.exception, at.exception
    text = " ".join(m.value for m in at.markdown) + " ".join(c.value for c in at.code)
    assert "example-agent-service" in text or "e2a_inherited" in text


def test_existing_pages_still_render():
    """Regression: studio addition must not break existing views.

    Overview contains st.page_link entries and is covered by full-app tests;
    isolate the pages that the original suite already exercised file-by-file.
    """
    for page in ("workflows", "agentic", "governance", "frameworks"):
        at = AppTest.from_file(str(ROOT / "showcase" / "views" / f"{page}.py"), default_timeout=30).run()
        assert not at.exception, (page, at.exception)


def test_requirements_still_streamlit_only():
    req = (ROOT / "requirements.txt").read_text().strip()
    assert req == "streamlit>=1.40"


def test_no_framework_imports_in_studio_module():
    src = STUDIO.read_text(encoding="utf-8")
    for forbidden in ("import e2a", "from e2a", "import a2c", "from a2c", "langchain", "openai"):
        assert forbidden not in src
