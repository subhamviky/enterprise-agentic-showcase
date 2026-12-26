"""The two small Streamlit files: app.py at the earlier address, and local_app.py for a reader's own machine."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from tools.website.pages import PAGES, SITE

ROOT = Path(__file__).resolve().parents[1]


def start(file: str = "local_app.py"):
    at = AppTest.from_file(str(ROOT / file), default_timeout=60).run()
    assert not at.exception, at.exception
    return at


def test_the_earlier_address_says_where_the_showcase_is():
    at = start("app.py")
    assert at.title[0].value == "The showcase has moved"
    assert at.get("link_button")[0].proto.url == SITE


@pytest.mark.parametrize("address,page", [(a, p) for p in PAGES for a in (p.slug, *p.old)], ids=lambda x: x if isinstance(x, str) else "")
def test_an_old_link_leads_to_its_page_and_keeps_its_choice(address, page, monkeypatch):
    """Runs app.py with a stand-in for st.navigation that opens the page of this address, as a browser does."""
    import runpy
    import streamlit as st
    opened, links = {}, []
    monkeypatch.setattr(st, "Page", lambda show, title, url_path, default: opened.setdefault(url_path, show))
    monkeypatch.setattr(st, "navigation", lambda pages, position: type("Nav", (), {"run": lambda self: None})())
    monkeypatch.setattr(st, "link_button", lambda label, url, type: links.append(url))
    monkeypatch.setattr(st, "query_params", type("Query", (), {"to_dict": lambda self: {"tab": "adaptive", "q": "a&b c"}})())
    runpy.run_path(str(ROOT / "app.py"))
    opened[address]()
    assert links == [f"{SITE}{page.slug}{'/' if page.slug else ''}?tab=adaptive&q=a%26b+c"]


def test_the_local_app_explains_itself_or_works():
    at = start()
    try:
        import genai_assistant_service  # noqa: F401
    except ImportError:
        assert any("needs the assistant package" in i.value for i in at.info)
        return
    at.session_state["live_who"] = "Ana · investigator"
    at.text_input[0].set_value("Propose a write-off for bank line L-1001").run()
    next(b for b in at.button if b.label == "Ask").click().run()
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


def test_an_example_button_loads_request_and_person():
    pytest.importorskip("genai_assistant_service")
    at = start()
    next(b for b in at.button if b.key == "ex_propose").click().run()
    assert at.text_input(key="live_text").value == "Propose a write-off for bank line L-1001"
    assert at.radio(key="live_who").value.startswith("Ana")
