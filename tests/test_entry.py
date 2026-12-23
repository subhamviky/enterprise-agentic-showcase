"""The overview opens with who built this and the three role paths, before the detail."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
POSITIONING = "Leading the agent creation for the core charges modules of an enterprise charges and settlement platform."
NEXT_LAYER = "Agentic AI is the next consumption layer after native UI and APIs."


def test_positioning_matches_the_profile_wording():
    from showcase.content import POSITIONING as STATEMENT, PROFESSIONAL_AGENTIC_AI_WORK
    assert PROFESSIONAL_AGENTIC_AI_WORK == POSITIONING
    assert STATEMENT.startswith(NEXT_LAYER) and "transactional and ledger consistency" in STATEMENT


def test_overview_shows_positioning_then_role_paths_before_the_detail():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not at.exception, at.exception
    subheaders = [s.value for s in at.subheader]
    assert subheaders[0] == "Start here"
    assert subheaders.index("Start here") < subheaders.index("How the pieces fit")
    text = " ".join(m.value for m in at.markdown)
    assert POSITIONING in text and NEXT_LAYER in text
    caption = " ".join(c.value for c in at.caption)
    assert "independent engineering with synthetic data" in caption and "not a production AI deployment" in caption


def test_every_role_path_names_a_page_in_the_navigation():
    from showcase.content import ROLE_PATHS
    app = (ROOT / "app.py").read_text()
    assert len(ROLE_PATHS) == 3
    for path in ROLE_PATHS:
        assert path["page"] in app and path["also"][0] in app
