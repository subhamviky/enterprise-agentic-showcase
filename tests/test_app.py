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
    at.radio(key="agentic_tab_radio").set_value("approval").run()
    for step in range(4):
        at.radio(key="ag_flow").set_value(step).run()
        assert not at.exception
    at.radio(key="ag_flow").set_value(2).run()
    assert any(m.label == "Ledger postings" and m.value == "1" for m in at.metric)
    at.radio(key="ag_flow").set_value(3).run()
    assert any(m.label == "Ledger postings" and m.value == "0" for m in at.metric)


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


def test_live_example_button_loads_request_and_person():
    pytest.importorskip("genai_assistant_service")
    at = AppTest.from_file(str(ROOT / "showcase/views/live.py"), default_timeout=60).run()
    next(b for b in at.button if b.key == "ex_propose").click().run()
    assert at.text_input(key="live_text").value == "Propose a write-off for bank line L-1001"
    assert at.radio(key="live_who").value.startswith("Ana")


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


def test_workflow_what_if_limit_changes_outcomes():
    at = AppTest.from_file(str(ROOT / "showcase/views/workflows.py"), default_timeout=30).run()
    at.number_input(key="wf_limit").set_value(500.0).run()
    assert not at.exception, at.exception


NAV_PAGES = ["showcase/views/overview.py", "showcase/views/developer_studio.py",
             "showcase/views/workflows.py", "showcase/views/agentic.py",
             "showcase/views/live.py", "showcase/views/governance.py", "showcase/views/frameworks.py",
             "showcase/views/concrete_agents.py", "showcase/views/request_builder.py",
             "showcase/views/config_builder.py", "showcase/views/api_builder.py",
             "showcase/views/managed_providers.py", "showcase/views/algorithms.py"]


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
    from showcase.content import FRAMEWORKS
    assert all(p.startswith(("e2a-framework", "e2a-orchestration", "a2c-framework", "e2a-managed-providers",
                             "capability-oriented-dsa"))
               for f in FRAMEWORKS for _, p in f["docs"])


def test_stale_modules_are_not_served_after_a_redeploy():
    import sys
    import types
    stale = types.ModuleType("showcase.content")         # an old copy, without the newer names
    sys.modules["showcase.content"] = stale
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not at.exception, at.exception
    assert hasattr(sys.modules["showcase.content"], "EVIDENCE_KINDS")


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


def test_recorded_answer_page_shows_short_ids_only():
    at = AppTest.from_file(str(ROOT / "showcase/views/agentic.py"), default_timeout=30).run()
    at.selectbox(key="ag_pick").set_value("explain-flag").run()
    shown = " ".join(m.value for m in at.markdown)
    assert "…" in shown and "-4c6e-9a7b-" not in shown


def test_adaptive_recording_and_replay():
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
    at = AppTest.from_file(str(ROOT / "showcase/views/agentic.py"), default_timeout=30).run()
    at.radio(key="agentic_tab_radio").set_value("adaptive").run()
    at.selectbox(key="adaptive_replay").set_value(5).run()
    assert not at.exception
    assert any(metric.label == "Ledger postings" and metric.value == "1" for metric in at.metric)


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
    at = AppTest.from_file(str(ROOT / "showcase/views/agentic.py"), default_timeout=30).run()
    assert recording["steps"][7]["conversation_version"] == 3
    at.radio(key="agentic_tab_radio").set_value("engineering").run()
    at.selectbox(key="engineering_replay").set_value(8).run()
    assert not at.exception
    assert any(metric.label == "Synthetic fixed fee" and metric.value == "5" for metric in at.metric)


def test_frameworks_page_links_to_distinct_studio_and_finance_destinations():
    at = AppTest.from_file(str(ROOT / "showcase/views/frameworks.py")).run()
    assert not at.exception, at.exception
    links = {element.proto.label: element.proto.url for element in at.get("link_button")}
    assert links["Open Agent Framework Studio"] == "/framework-studio"
    assert links["Open Finance Assistant replay"] == "/finance-assistant?tab=adaptive"
    assert links["Open the E2A Framework Documentation"] == "https://subhamviky.github.io/e2a-docs/"
    assert links["Architecture journey"].endswith("/docs/architecture-journey/README.md")


def test_concrete_agents_page_offers_three_role_paths_and_labels_pending_evidence():
    at = AppTest.from_file(str(ROOT / "showcase/views/concrete_agents.py"), default_timeout=30).run()
    assert not at.exception, at.exception
    text = " ".join(m.value for m in at.markdown)
    for role in ("Applied AI architect / specialist solutions architect",
                 "Forward deployed engineer / applied AI engineer",
                 "Agentic AI platform architect"):
        assert role in text
    titles = at.selectbox[0].options
    assert len(titles) == 13
    pending = [t for t in titles if "pending owner run" in t]
    assert pending == []                                       # both owner runs now have committed evidence
    assert "12. Live Gemini evidence (recorded 2026-12-21)" in titles
    hosted = [t for t in titles if t.startswith("13. Hosted A2A specialist")]
    assert hosted == ["13. Hosted A2A specialist (owner run 2026-12-21)"]   # one dated run, as evidenced
    info = " ".join(i.value for i in at.info)
    assert "recorded on 2026-12-21 and CI replays the recording" in info and "production" not in info.lower()


def test_overview_links_each_role_path():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    text = " ".join(m.value for m in at.markdown)
    assert "Choose a path by role" in text


def test_every_framework_card_links_a_design_document():
    from showcase.content import FRAMEWORKS
    names = [f["name"] for f in FRAMEWORKS]
    assert "e2a-orchestration" in names
    for f in FRAMEWORKS:
        assert any("/docs/" in p for _, p in f["docs"]), f["name"]


# Pages renamed on 22 Dec 2026: the old paths stay reachable as hidden redirects, so shared links keep working.
NEW_PATHS = {"framework-studio": "Agent Framework Studio", "request-builder": "Request builder", "config-builder": "Configuration builder", "api-builder": "API request builder", "payments-reconciliation": "Payments and reconciliation",
             "agent-patterns": "Agent patterns: MCP, RAG, A2A", "finance-assistant": "Finance AI assistant",
             "guardrails": "Guardrails and controls", "docs": "Docs, repos and skills", "run-locally": "Run it locally",
             "managed-providers": "Managed AI providers", "capability-algorithms": "Capability-oriented algorithms"}
OLD_TO_NEW = {"developer-studio": "framework-studio", "workflows": "payments-reconciliation",
              "concrete-agents": "agent-patterns", "agentic-ai-scenarios": "finance-assistant",
              "governance": "guardrails", "frameworks": "docs", "live": "run-locally"}



def _app_source_pages():
    """app.py's pages from its source: variable -> (url_path, title, visibility), and OLD_PATHS old -> variable."""
    import ast
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    pages, old_paths = {}, {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name, value = node.targets[0].id, node.value
            if isinstance(value, ast.Call) and getattr(value.func, "attr", "") == "Page":
                kw = {k.arg: ast.literal_eval(k.value) for k in value.keywords
                      if isinstance(k.value, ast.Constant)}
                pages[name] = (kw.get("url_path"), kw.get("title"))
            if name == "OLD_PATHS":
                old_paths = {ast.literal_eval(k): v.id for k, v in zip(value.keys, value.values)}
    return pages, old_paths


def test_sidebar_shows_the_new_names():
    pages, _ = _app_source_pages()
    shown = {path: title for path, title in pages.values() if path}
    assert shown == NEW_PATHS


@pytest.mark.parametrize("old,new", sorted(OLD_TO_NEW.items()))
def test_old_paths_redirect_to_the_renamed_page(old, new):
    pages, old_paths = _app_source_pages()
    assert pages[old_paths[old]][0] == new
    src = (ROOT / "app.py").read_text(encoding="utf-8")
    assert 'visibility="hidden"' in src and "st.switch_page(target, query_params=dict(st.query_params))" in src


def test_app_with_redirects_starts():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception, at.exception


def test_sidebar_groups_pages_into_four_sections():
    import ast
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    sections = next(ast.literal_eval(ast.unparse(k)) for node in tree.body if isinstance(node, ast.Assign)
                    and getattr(node.targets[0], "id", "") == "pages" and isinstance(node.value, ast.Dict)
                    for k in [ast.List(elts=node.value.keys)])
    assert sections == ["Start", "Applications", "Platforms", "Builders"]
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception, at.exception

