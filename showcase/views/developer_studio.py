"""E2A & A2C Developer Studio — read-only guided tour.

Four views (tour / capabilities / patterns / build). Data-driven fixtures only.
No runtime framework imports, no network calls at render, no generation UI.
"""
from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from showcase.studio_evidence import EVIDENCE
from showcase.ui import header

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "studio"
VIEWS = ("tour", "capabilities", "patterns", "build")
VIEW_LABELS = {
    "tour": "Tour",
    "capabilities": "Capabilities",
    "patterns": "Patterns",
    "build": "Build",
}
FAMILIES = ("All", "E2A", "E2A orchestration", "A2C")


def _load_json(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def _pins() -> dict:
    return _load_json("studio_pins.json")


def _catalog() -> dict:
    return _load_json("catalog.json")


def _patterns() -> dict:
    return _load_json("patterns.json")


def _build_fixture() -> dict:
    return _load_json("build_fixture.json")


def _demonstrates() -> dict:
    return _load_json("demonstrates.json")


def _atoms(value) -> list[str]:
    if isinstance(value, str):
        value = [value]
    atoms = list(value or [])
    unknown = [a for a in atoms if a not in EVIDENCE]
    if unknown:
        raise ValueError(f"unknown evidence label: {unknown}")
    return atoms


def _chips(value) -> None:
    atoms = _atoms(value)
    st.markdown(" ".join(f"`{a}`" for a in atoms))


def _evidence_key() -> None:
    with st.expander("How to read the evidence labels", expanded=False):
        for key, meaning in EVIDENCE.items():
            st.markdown(f"`{key}` — {meaning}")


def _gh(repo: str, path: str = "", ref: str = "main") -> str:
    base = f"https://github.com/subhamviky/{repo}"
    if path:
        return f"{base}/blob/{ref}/{path}"
    return base


def _release_strip(pins: dict) -> None:
    e2a = pins.get("e2a_framework", {})
    a2c = pins.get("a2c_framework", {})
    orch = pins.get("e2a_orchestration", {})
    managed = pins.get("e2a_managed_providers", {})
    with st.expander("Verified release pins (secondary)", expanded=False):
        st.caption(
            f"E2A `{e2a.get('tag', '?')}` (`{str(e2a.get('commit', ''))[:12]}…`) · "
            f"orchestration `{orch.get('version', '?')}` (`{str(orch.get('commit', ''))[:12]}…`) · "
            f"A2C `{a2c.get('tag', '?')}` (`{str(a2c.get('commit', ''))[:12]}…`) · "
            f"managed providers `{managed.get('version', '?')}` (`{str(managed.get('commit', ''))[:12]}…`)"
        )
        st.caption(pins.get("compatibility_note") or pins.get("notes", ""))


TOUR_DOT = """
digraph family {
  rankdir=LR;
  node [shape=box, style=rounded, fontsize=10, height=0.35];
  P0 -> G2C -> A2C -> E2A -> Orch;
}
"""

PATTERN_DOT = {
    "llm-only": "digraph { rankdir=LR; Request -> Model -> Answer; }",
    "deterministic": "digraph { rankdir=LR; Request -> Capability -> Result; }",
    "adaptive": "digraph { rankdir=LR; Question -> AdaptiveEvidenceAgent -> ScopedRead -> Propose; }",
    "specialist": "digraph { rankdir=LR; Parent -> LogicalRead -> Specialist -> Evidence; }",
    "governed-workflow": "digraph { rankdir=LR; Propose -> Dispatcher -> Approval -> BaseWorkflow -> Readback; }",
}


def _studio_location(view: str, *, q: str | None = None, pattern: str | None = None) -> None:
    """Write the studio URL in one history entry.

    Assigning view and q separately each pushes a browser entry, so Back
    stops on the view without the search.
    """
    params: dict[str, str] = {"view": view}
    if view == "capabilities" and q:
        params["q"] = q
    if view == "patterns" and pattern:
        params["pattern"] = pattern
    st.query_params.from_dict(params)


def _clear_applied_search() -> None:
    st.session_state.pop("_studio_q_applied", None)


def _on_view_change() -> None:
    view = st.session_state["studio_view_radio"]
    pattern = None
    if view == "patterns":
        pattern = st.session_state.get("studio_pattern_select") or st.query_params.get("pattern")
    _studio_location(view, pattern=pattern or None)
    if view != "capabilities":
        _clear_applied_search()


def _on_pattern_change() -> None:
    _studio_location("patterns", pattern=st.session_state["studio_pattern_select"])


def _open_view(view: str, *, q: str | None = None) -> None:
    _clear_applied_search()
    _studio_location(view, q=q)
    st.rerun()


def render_tour(pins: dict) -> None:
    st.markdown("### Governed AI agents for the enterprise: E2A runs them, A2C builds them.")
    st.markdown("Explore what each framework does, how the pieces fit, and where the evidence is. Read-only, no sign-in.")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**I'm hiring (2 min)**")
        st.markdown("See what this demonstrates and follow one example end to end.")
        if st.button("Open Patterns", key="jump_patterns_lead"):
            _open_view("patterns")
    with c2:
        st.markdown("**I'm an architect (5 min)**")
        st.markdown("Compare the five execution patterns and what each framework owns.")
        if st.button("Open Capabilities", key="jump_caps_arch"):
            _open_view("capabilities")
    with c3:
        st.markdown("**I'm an engineer**")
        st.markdown("Browse exact symbols and source links, and the generated-project walkthrough.")
        if st.button("Open Build", key="jump_build_eng"):
            _open_view("build")

    st.graphviz_chart(TOUR_DOT, width="stretch")
    st.caption("Controls: identity, approval, idempotency.")
    st.caption("Build-time produces the shell. Runtime executes it.")

    st.markdown("### What this demonstrates")
    for item in _demonstrates().get("items", []):
        st.markdown(item["claim"])
        _chips(item.get("evidence_kind"))
        label = item.get("label") or "Open"
        if st.button(label, key=f"demo_{item['id']}"):
            _open_view(item.get("view") or "tour", q=item.get("catalog_ref") or None)

    st.markdown("### Follow one example")
    st.markdown(
        "Adaptive pattern → [Finance GenAI Assistant — Interactive Replay](/agentic-ai-scenarios?tab=adaptive) "
        "→ Dispatcher under Capabilities."
    )

    with st.expander("Plain-English background", expanded=False):
        st.markdown(
            "Organizations need agentic features that reuse the same controls as the rest of the platform: "
            "identity, tenancy, budgets, approvals, idempotency and audit. Ad-hoc scripts and unbounded tool loops do not meet that bar."
        )
        st.markdown(
            "- **E2A** — runtime contracts for governed agents, workflows, capabilities, context and budgets.\n"
            "- **e2a-orchestration** — optional adaptive evidence loop, governed model bridge, retrieval tool and a Dispatcher.\n"
            "- **Managed providers** — configuration-based model selection behind `BaseLLMAgentService`.\n"
            "- **P0 / G2C / A2C** — build-time bootstrap and generation of E2A-compatible shells.\n"
            "- **AI-DLC** — multi-step engineering assistance under the same style of gates, replayed offline here."
        )
    with st.expander("How the pieces fit", expanded=False):
        st.code(
            "Build-time:  P0 bootstrap → G2C / A2C generators → application code and tests\n"
            "Runtime:     RequestContext → agents / adaptive evidence → (optional) Dispatcher + BaseWorkflow\n"
            "Controls:    identity, tenant, budget, approval digests, idempotency, readback",
            language="text",
        )
    with st.expander("When to use which pattern", expanded=False):
        st.markdown("**LLM-only** — one model call, no tools.")
        st.markdown("**Adaptive evidence** — the model may request scoped reads, then propose.")
        st.markdown("**Governed workflow** — a material change goes through Dispatcher and BaseWorkflow.")
        st.caption("Deterministic and specialist-delegation patterns sit between these. Open Patterns for all five.")
    with st.expander("What this page does not claim", expanded=False):
        st.markdown(
            "- Not a production load or a joint product matrix.\n"
            "- Not a generation UI. Build loads a static fixture.\n"
            "- Not live framework execution."
        )
    _release_strip(pins)


def render_capabilities(catalog: dict, pins: dict) -> None:
    st.markdown("Curated symbols, grouped by purpose. Each entry is verified in its owning repository at the pin.")
    entries = [e for g in catalog.get("groups", []) for e in g.get("entries", [])]
    q_param = (st.query_params.get("q") or "").strip()
    if q_param and st.session_state.get("_studio_q_applied") != q_param:
        st.session_state["studio_cap_search"] = q_param
        st.session_state["_studio_q_applied"] = q_param
    query = st.text_input("Search", placeholder="Search symbols, e.g. Dispatcher, approval, budget", key="studio_cap_search")
    categories = ["All"] + sorted({e.get("category") or "other" for e in entries})
    category = st.selectbox("Category", categories, index=0, key="studio_cap_category")
    family = st.selectbox("Family", list(FAMILIES), index=0, key="studio_cap_family")
    needle = query.strip().lower()

    def matches(item: dict) -> bool:
        if category != "All" and (item.get("category") or "other") != category:
            return False
        if family != "All" and item.get("family") != family:
            return False
        if not needle:
            return True
        blob = " ".join(
            str(item.get(k) or "") for k in ("symbol", "title", "plain_purpose", "family")
        ).lower()
        return needle in blob

    shown = [e for e in entries if matches(e)]
    st.caption(f"Showing {len(shown)} of {len(entries)}")
    if not shown:
        st.info("No symbols match that search.")
        _release_strip(pins)
        return
    for group in catalog.get("groups", []):
        group_items = [e for e in group.get("entries", []) if matches(e)]
        if not group_items:
            continue
        st.subheader(group.get("title", group.get("id", "Group")))
        for item in group_items:
            symbol = item.get("symbol") or item.get("title") or "?"
            purpose = item.get("plain_purpose", "")
            with st.expander(f"{symbol} — {purpose[:80]}", expanded=False):
                _chips(item.get("evidence_kind"))
                if purpose:
                    st.markdown(purpose)
                cols = st.columns(3)
                cols[0].markdown(f"**Family:** `{item.get('family', '?')}`")
                cols[1].markdown(f"**Package:** `{item.get('package', '?')}`")
                cols[2].markdown(f"**Category:** `{item.get('category', '?')}`")
                if item.get("use_when"):
                    st.markdown(f"**Use when:** {item['use_when']}")
                if item.get("avoid_when"):
                    st.markdown(f"**Avoid when:** {item['avoid_when']}")
                if item.get("relationship"):
                    st.caption(f"Extension / relationship: {item['relationship']}")
                if item.get("limitations"):
                    st.caption(f"Limitations: {item['limitations']}")
                src = item.get("source") or {}
                if src.get("path"):
                    st.markdown(f"[Source at pin]({_gh(src.get('repo') or 'e2a-framework', src['path'], src.get('ref') or 'main')})")
                if item.get("docs_url"):
                    st.markdown(f"[Docs]({item['docs_url']})")
    _release_strip(pins)


def render_patterns(pins: dict) -> None:
    data = _patterns()
    st.markdown("Five predefined execution patterns. This is not a configurable agent generator.")
    items = data.get("patterns", [])
    rows = [
        {
            "Pattern": item["title"],
            "When to use": item.get("summary") or item.get("why_pattern", ""),
            "Material write": "yes" if item["id"] == "governed-workflow" else "no",
        }
        for item in items
    ]
    st.table(rows)
    labels = {p["id"]: p["title"] for p in items}
    ids = [p["id"] for p in items]
    raw = (st.query_params.get("pattern") or "").strip().lower()
    selected = raw if raw in ids else ids[0]
    if st.session_state.get("studio_pattern_select") != selected:
        st.session_state["studio_pattern_select"] = selected
    choice = st.selectbox(
        "Execution pattern",
        options=ids,
        format_func=lambda i: labels.get(i, i),
        key="studio_pattern_select",
        on_change=_on_pattern_change,
    )
    pattern = next(p for p in items if p["id"] == choice)
    st.subheader(pattern["title"])
    _chips(pattern.get("evidence_kind"))
    if pattern.get("where_seen"):
        st.info(pattern["where_seen"])
    replay = pattern.get("replay") or {}
    if replay.get("tab"):
        st.link_button(
            f"See it in action: {replay.get('label', 'Open')}",
            f"{replay['page']}?tab={replay['tab']}",
        )
    elif replay.get("page") == "/financial-workflows":
        st.page_link("showcase/views/workflows.py", label=f"See it in action: {replay.get('label', 'Open')}")
    with st.expander("Execution lifecycle", expanded=False):
        st.graphviz_chart(PATTERN_DOT.get(pattern["id"], "digraph { A -> B; }"), width="stretch")
    st.markdown(f"**Business requirement.** {pattern['business_requirement']}")
    st.markdown(f"**Why this pattern.** {pattern['why_pattern']}")
    st.markdown(f"**Framework entry point.** `{pattern['entry_point']}`")
    st.markdown("**Reusable capabilities**")
    for cap in pattern.get("reusable_capabilities", []):
        st.markdown(f"- {cap}")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Framework owns**")
        st.markdown(pattern["relationships"])
    with c2:
        st.markdown("**Application owns**")
        st.markdown(pattern["application_owns"])
    st.markdown(f"**Enterprise controls.** {pattern['controls']}")
    st.markdown("**Deliberately not used**")
    for x in pattern.get("not_used", []):
        st.markdown(f"- {x}")
    st.markdown("**Source and evidence**")
    for ref in pattern.get("source_refs", []):
        st.markdown(f"- [{ref.get('label', 'source')}]({_gh(ref['repo'], ref.get('path', ''), ref.get('ref', 'main'))})")
    _release_strip(pins)


def render_build(pins: dict) -> None:
    fixture = _build_fixture()
    prov = fixture.get("provenance") or {}
    st.markdown("Build-time consumption of **P0 → G2C → A2C → AI-DLC**. Studio loads a static fixture. Generation is not executed in this app.")
    _chips(prov.get("evidence_kind"))
    for stage in fixture.get("stages", []):
        st.markdown(f"**{stage['title']}.** {stage['summary']}")
    st.subheader(fixture.get("title", "Fixture"))
    st.caption(prov.get("scaffold_note", ""))
    st.markdown(f"**Business requirement.** {fixture.get('business_requirement', '')}")
    with st.expander("How this fixture was produced", expanded=False):
        st.markdown("**Command**")
        st.code(prov.get("generator_command") or fixture.get("cli", ""), language="bash")
        st.markdown(
            f"A2C `{prov.get('a2c_tag')}` at `{str(prov.get('a2c_commit', ''))[:12]}`. "
            f"Request sha256 `{prov.get('request_sha256', '—')}`. {prov.get('generated_tests', '')}"
        )
        st.link_button(
            "Reproduction transcript",
            "https://github.com/subhamviky/enterprise-agentic-showcase/blob/main/data/studio/build_verification.txt",
        )
    st.markdown("**Validated request** (from pinned A2C example path)")
    st.code(json.dumps(fixture.get("request", {}), indent=2), language="json")
    st.markdown("**Local CLI (documentation only)**")
    st.code(fixture.get("cli", ""), language="bash")
    st.caption(fixture.get("cli_note", ""))
    st.markdown("**Representative project tree**")
    st.code("\n".join(fixture.get("project_tree") or []), language="text")
    st.markdown("**Generated class shell — framework extension points**")
    st.code(fixture.get("representative_class", ""), language="python")
    st.warning(
        "The generator provides the class shell, the hook names and a placeholder `_evaluate_output` that returns `1.0`. "
        "The application must add acceptance criteria (valid JSON, required fields, citations). "
        "Returning 1.0 accepts any parseable output. It is not completed business logic."
    )
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Framework-owned**")
        for x in fixture.get("framework_owns", []):
            st.markdown(f"- {x}")
    with c2:
        st.markdown("**Application-owned**")
        for x in fixture.get("application_owns", []):
            st.markdown(f"- {x}")
    st.markdown(
        "The image-py-service scaffold is a verified generation example. "
        "It is not the Finance GenAI Assistant. The assistant is a completed application that consumes the same contracts."
    )
    a2c = pins.get("a2c_framework", {})
    st.link_button("A2C examples/requests at pin", _gh("a2c-framework", "examples/requests", a2c.get("commit", "main")))
    st.link_button("A2C README at pin", _gh("a2c-framework", "", a2c.get("commit", "main")))
    _release_strip(pins)


def main() -> None:
    header(
        "E2A & A2C Developer Studio",
        "explore",
        intro="Pick a view to explore the frameworks. Static, read-only and based on pinned source.",
    )
    pins = _pins()
    catalog = _catalog()
    raw = (st.query_params.get("view") or "tour").strip().lower()
    view = raw if raw in VIEWS else "tour"
    if st.session_state.get("studio_view_radio") != view:
        st.session_state["studio_view_radio"] = view
    st.radio(
        "View",
        options=list(VIEWS),
        format_func=lambda v: VIEW_LABELS[v],
        horizontal=True,
        key="studio_view_radio",
        label_visibility="collapsed",
        on_change=_on_view_change,
    )
    view = st.session_state["studio_view_radio"]
    if view != "capabilities":
        _clear_applied_search()
    if view == "tour":
        render_tour(pins)
    elif view == "capabilities":
        render_capabilities(catalog, pins)
    elif view == "patterns":
        render_patterns(pins)
    else:
        render_build(pins)
    _evidence_key()


main()
