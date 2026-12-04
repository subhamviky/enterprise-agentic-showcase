import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["workflows", "agentic", "governance", "frameworks"]


@pytest.mark.parametrize("page", PAGES)
def test_page_renders_without_error(page):
    at = AppTest.from_file(str(ROOT / "showcase" / "views" / f"{page}.py"), default_timeout=30).run()
    assert not at.exception, at.exception


def test_workflow_step_slider_moves():
    at = AppTest.from_file(str(ROOT / "showcase/views/workflows.py"), default_timeout=30).run()
    at.slider(key="wf_step").set_value(14).run()
    assert not at.exception


def test_approval_flow_posts_once():
    at = AppTest.from_file(str(ROOT / "showcase/views/agentic.py"), default_timeout=30).run()
    for step in range(4):
        at.tabs[1].radio(key="ag_flow").set_value(step).run()
        assert not at.exception
    assert "Ledger postings so far: 1" in str(at.tabs[1].get("progress")[0].proto)


def test_recordings_exactly_one_posting_and_no_identifiers():
    a = json.loads((ROOT / "data/recordings/assistant_standins.json").read_text())
    assert sum(i["new_postings"] for i in a["items"]) == 1
    assert all(i["writes"] == 0 for i in a["items"] if i["id"] != "approve")
    text = "".join(p.read_text() for p in (ROOT / "data/recordings").glob("*.json"))
    for forbidden in ("iam.gserviceaccount", "finance-ai-landscape", "Bearer ", "projects/"):
        assert forbidden not in text


def test_app_entrypoint_and_links():
    from showcase.content import FRAMEWORKS, PROJECTS
    assert len(PROJECTS) == 4 and all(f["docs"] for f in FRAMEWORKS)
    assert (ROOT / "app.py").exists()


def test_full_app_starts_on_overview():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not at.exception, at.exception
    assert at.title[0].value == "Enterprise Agentic Showcase"


def test_live_page_degrades_without_package_or_works_with_it():
    at = AppTest.from_file(str(ROOT / "showcase/views/live.py"), default_timeout=60).run()
    assert not at.exception, at.exception
    try:
        import genai_assistant_service  # noqa: F401
    except ImportError:
        assert any("optional" in i.value for i in at.info)
        return
    at.session_state["live_who"] = "Ana · investigator"
    at.text_input[0].set_value("Propose a write-off for bank line L-1001").run()
    at.button[0].click().run()
    assert not at.exception, at.exception
    assert any("Waiting for approval" in m.value for m in at.markdown)
    at.session_state["live_who"] = "Ana again · investigator (the same person who proposed)"
    at.run()
    next(b for b in at.button if b.label.startswith("Approve as")).click().run()
    assert any("Refused" in e.value for e in at.error)
    assert at.metric[0].value == "0"
    at.session_state["live_who"] = "Bo · finance-approver"
    at.run()
    next(b for b in at.button if b.label.startswith("Approve as")).click().run()
    assert at.metric[0].value == "1"
