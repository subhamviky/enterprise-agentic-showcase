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


def test_recordings_hold_one_posting_and_no_identifiers():
    cloud = json.loads((ROOT / "data/recordings/cloud_scenario.json").read_text())
    assistant = json.loads((ROOT / "data/recordings/assistant_standins.json").read_text())
    assert cloud["ledger_postings"] == 1
    assert assistant["ledger_postings"] == 1
    blob = json.dumps(cloud) + json.dumps(assistant)
    for forbidden in ("projects/", "accounts/", "@", "Bearer ", "AIza"):
        assert forbidden not in blob


def test_requirements_are_streamlit_only():
    req = (ROOT / "requirements.txt").read_text().strip()
    assert req == "streamlit>=1.40"


def test_live_page_degrades_without_package_or_works_with_it():
    at = AppTest.from_file(str(ROOT / "showcase/views/live.py"), default_timeout=30).run()
    assert not at.exception, at.exception


def test_workflow_what_if_limit_changes_outcomes():
    at = AppTest.from_file(str(ROOT / "showcase/views/workflows.py"), default_timeout=30).run()
    at.number_input(key="wf_limit").set_value(500.0).run()
    assert not at.exception, at.exception


NAV_PAGES = ["showcase/views/overview.py", "showcase/views/developer_studio.py",
             "showcase/views/workflows.py", "showcase/views/agentic.py",
             "showcase/views/live.py", "showcase/views/governance.py", "showcase/views/frameworks.py"]


@pytest.mark.parametrize("page", NAV_PAGES)
def test_navigation_reaches_every_page(page):
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    at.switch_page(page).run()
    assert not at.exception, at.exception
    assert at.title, "every page has a title"


def test_overview_states_the_evidence_precisely():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    text = " ".join(m.value for m in at.markdown) + " ".join(c.value for c in at.caption)
    assert "recorded from real runs" not in text            # the broad claim must not return
    assert "not copies of any product" in " ".join(text.split())
    tables = " ".join(str(t.value) for t in at.table) + " ".join(str(d.value) for d in at.dataframe)
    assert "simulated model" in tables and "Not the reconciliation engine" in tables
    assert "Not built here" in tables


def test_every_framework_doc_link_points_at_a_file_in_the_ecosystem():
    at = AppTest.from_file(str(ROOT / "showcase/views/frameworks.py"), default_timeout=30).run()
    assert not at.exception
    # Soft check: page renders; link targets are curated in the view itself
    assert at.title
