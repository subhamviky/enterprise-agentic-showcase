"""Tests for the E2A & A2C Developer Studio page."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
STUDIO = ROOT / "showcase" / "views" / "developer_studio.py"
DATA = ROOT / "data" / "studio"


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


def test_studio_navigation_from_app():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception, at.exception
    at.switch_page("showcase/views/developer_studio.py").run()
    assert not at.exception, at.exception
    assert any("Developer Studio" in t.value for t in at.title)


def test_studio_view_radio_defaults_to_tour():
    at = AppTest.from_file(str(STUDIO), default_timeout=30).run()
    assert not at.exception
    # Radio should be present; default view is tour
    assert at.radio
    text = " ".join(m.value for m in at.markdown)
    assert "read-only guided tour" in text.lower() or "guided tour" in text.lower()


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
