"""E2A & A2C Developer Studio — read-only guided tour.

Four views (tour / capabilities / patterns / build). Data-driven fixtures only.
No runtime framework imports, no network calls at render, no generation UI.
"""
from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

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


def _sync_view() -> str:
    params = st.query_params
    raw = (params.get("view") or "tour").strip().lower()
    view = raw if raw in VIEWS else "tour"
    if params.get("view") != view:
        st.query_params["view"] = view
    return view


def _set_view(view: str) -> None:
    if view not in VIEWS:
        view = "tour"
    st.query_params["view"] = view


def _release_strip(pins: dict) -> None:
    e2a = pins.get("e2a_framework", {})
    a2c = pins.get("a2c_framework", {})
    orch = pins.get("e2a_orchestration", {})
    with st.expander("Verified release pins (secondary)", expanded=False):
        st.caption(
            f"E2A `{e2a.get('tag', '?')}` (`{e2a.get('commit', '')[:12]}…`) · "
            f"orchestration `{orch.get('version', '?')}` (`{orch.get('commit', '')[:12]}…`) · "
            f"A2C `{a2c.get('tag', '?')}` (`{a2c.get('commit', '')[:12]}…`) · "
            f"pins dated {pins.get('generated_at', '?')}"
        )
        st.caption(
            "Dependency combinations are verified pairwise where noted in each package README. "
            "Studio does not claim a single joint product matrix for every symbol shown."
        )


def _gh(repo: str, path: str = "", ref: str = "main") -> str:
    base = f"https://github.com/subhamviky/{repo}"
    if path:
        return f"{base}/blob/{ref}/{path}"
    return base


def _evidence_label(kind: str | None) -> str:
    labels = {
        "source-inspected": "source-inspected",
        "offline-test": "offline-test",
        "illustrative": "illustrative",
        "recording": "recording",
    }
    return labels.get(kind or "", kind or "unlabeled")


def _evidence_legend() -> None:
    st.caption(
        "Evidence: `source-inspected` (symbol verified in pinned source) · "
        "`offline-test` (fixture or generated tests run offline) · "
        "`recording` (replayed capture) · `illustrative` (shape only, not a verified run)."
    )


TOUR_DOT = """
digraph family {
  rankdir=LR;
  node [shape=box, style=rounded];
  subgraph cluster_build { label="Build-time"; P0; G2C; A2C; }
  subgraph cluster_run { label="Runtime"; E2A; Orch; }
  subgraph cluster_ctrl { label="Controls"; Identity; Approval; Idempotency; }
  P0 -> G2C -> A2C -> E2A;
  E2A -> Orch;
  E2A -> Identity;
  E2A -> Approval;
  E2A -> Idempotency;
}
"""

PATTERN_DOT = {
    "llm-only": "digraph { rankdir=LR; Request -> Model -> Answer; }",
    "deterministic": "digraph { rankdir=LR; Request -> Capability -> Result; }",
    "adaptive": "digraph { rankdir=LR; Question -> AdaptiveEvidenceAgent -> ScopedRead -> Propose; }",
    "specialist": "digraph { rankdir=LR; Parent -> LogicalRead -> Specialist -> Evidence; }",
    "governed-workflow": "digraph { rankdir=LR; Propose -> Dispatcher -> Approval -> BaseWorkflow -> Readback; }",
}


def render_tour(pins: dict) -> None:
    st.markdown(
        "### The enterprise problem\n"
        "Organizations need **agentic and generative features** that reuse the same controls as the rest of the "
        "platform: identity, tenancy, budgets, approvals, idempotency and audit. Ad-hoc scripts and unbounded "
        "tool loops do not meet that bar."
    )
    st.markdown(
        "### What the framework family is for\n"
        "- **E2A** — runtime contracts for governed agents, workflows, capabilities, context and budgets.\n"
        "- **e2a-orchestration** — optional adaptive evidence loop, governed model bridge, retrieval tool, "
        "logical capability tools and a **Dispatcher** for material proposals.\n"
        "- **Managed providers** — configuration-based model provider selection behind `BaseLLMAgentService`.\n"
        "- **P0 / G2C / A2C** — build-time bootstrap and governed generation of E2A-compatible application shells.\n"
        "- **AI-DLC** — multi-step engineering assistance under the same style of gates (replayed offline here)."
    )
    st.markdown("### Build-time vs runtime")
    st.code(
        "Build-time:  P0 bootstrap → G2C / A2C generators → application code & tests\n"
        "Runtime:     RequestContext → agents / adaptive evidence → (optional) Dispatcher + BaseWorkflow\n"
        "Controls:    identity, tenant, budget, approval digests, idempotency, readback",
        language="text",
    )
    st.markdown("### Framework family")
    st.graphviz_chart(TOUR_DOT, width="stretch")
    st.caption("Build-time produces the shell. Runtime executes it. Controls stay outside the model.")

    st.markdown("### One use case across the tour")
    st.info(
        "Finance exception investigation: Adaptive evidence gathers records, then a governed workflow "
        "proposes a write-off that a second person approves. See Adaptive and Governed workflow under Patterns, "
        "AdaptiveEvidenceAgent and Dispatcher under Capabilities, and the Finance GenAI Assistant — Interactive Replay "
        "under Agentic AI scenarios. The Build fixture is a different, verified scaffold (image-py-service); "
        "it shows how a shell is generated, not the assistant implementation."
    )

    st.markdown("### When to use which pattern")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**LLM-only**")
        st.caption("One model call, no tools. Use for classification or a single answer when evidence is already in the prompt.")
    with c2:
        st.markdown("**Adaptive evidence**")
        st.caption("The model may request scoped reads, then propose. Use when the answer depends on live or recorded data.")
    with c3:
        st.markdown("**Governed workflow**")
        st.caption("Material change goes through Dispatcher + BaseWorkflow. Use when money, approvals or idempotency matter.")
    st.caption("Deterministic and specialist-delegation patterns sit between these; open Patterns for the full five.")

    st.markdown("### Three visitor paths")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**Hiring leader (~2 min)**")
        st.markdown("Stay on **Tour**, open one **Pattern**, note evidence labels—not product marketing claims.")
        if st.button("Open Patterns", key="jump_patterns_lead"):
            _set_view("patterns")
            st.rerun()
    with c2:
        st.markdown("**Architect (~5 min)**")
        st.markdown("**Patterns** → governed workflow vs adaptive; **Capabilities** filter; pin strip below.")
        if st.button("Open Capabilities", key="jump_caps_arch"):
            _set_view("capabilities")
            st.rerun()
    with c3:
        st.markdown("**Engineer**")
        st.markdown("**Build** fixture + CLI; expand capability source links; Engineering AI-DLC replay in Agentic scenarios.")
        if st.button("Open Build", key="jump_build_eng"):
            _set_view("build")
            st.rerun()
    st.markdown(
        "### Where to go next\n"
        "- Sidebar views: Capabilities, Patterns, Build (use the control above or the buttons)\n"
        "- Sidebar pages: **Agentic AI scenarios** (adaptive + Engineering AI-DLC), **Financial workflows**, "
        "**Governance**, **Frameworks and docs**."
    )
    with st.expander("What this page does not claim", expanded=False):
        st.markdown(
            "- Not a production load or joint product matrix for every symbol shown.\n"
            "- Not a generation UI; the Build view loads a static fixture only.\n"
            "- Not live framework execution; no E2A/A2C imports, model calls or network at render.\n"
            "- Catalog entries are curated and source-inspected at the pins below; omitted symbols stay omitted."
        )
    _release_strip(pins)


def render_capabilities(catalog: dict, pins: dict) -> None:
    st.markdown(
        "Curated symbols only, grouped by purpose. Each entry is verified in its **owning** repository at the pin."
    )
    if catalog.get("evidence_note"):
        st.caption(catalog["evidence_note"])
    _evidence_legend()

    categories = sorted(
        {
            e.get("category") or g.get("id") or "other"
            for g in catalog.get("groups", [])
            for e in g.get("entries", [])
        }
    )
    selected = st.multiselect(
        "Filter by category",
        options=categories,
        default=categories,
        key="studio_cap_filter",
    )
    if not selected:
        st.info("Select at least one category.")
        _release_strip(pins)
        return

    for group in catalog.get("groups", []):
        entries = [
            e
            for e in group.get("entries", [])
            if (e.get("category") or group.get("id")) in selected
        ]
        if not entries:
            continue
        st.subheader(group.get("title", group.get("id", "Group")))
        for item in entries:
            symbol = item.get("symbol") or item.get("title") or "?"
            purpose = item.get("plain_purpose", "")
            kind = _evidence_label(item.get("evidence_kind"))
            with st.expander(f"{symbol} · {kind} — {purpose[:80]}", expanded=False):
                st.caption(f"Evidence: `{kind}`")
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
                    repo = src.get("repo") or "e2a-framework"
                    ref = src.get("ref") or "main"
                    st.markdown(f"[Source at pin]({_gh(repo, src['path'], ref)})")
                if item.get("docs"):
                    st.caption(f"Docs: {item['docs']}")

    omitted = catalog.get("intentionally_omitted") or []
    if omitted:
        st.subheader("Intentionally omitted")
        for row in omitted:
            st.markdown(f"- `{row.get('candidate', '?')}` — {row.get('reason', '')}")
    _release_strip(pins)


def render_patterns(pins: dict) -> None:
    data = _patterns()
    st.markdown(
        "Five **predefined** execution patterns. Select one to see the business need, framework entry point, "
        "what you inherit vs implement, and evidence. This is not a configurable agent generator."
    )
    if data.get("evidence_note"):
        st.caption(data["evidence_note"])
    _evidence_legend()
    rows = [
        {
            "Pattern": item["title"],
            "When": item["why_pattern"][:80],
            "Entry": item["entry_point"],
            "Material write": "yes" if item["id"] == "governed-workflow" else "no",
        }
        for item in data.get("patterns", [])
    ]
    st.dataframe(rows, hide_index=True, width="stretch")

    items = data.get("patterns", [])
    labels = {p["id"]: p["title"] for p in items}
    ids = [p["id"] for p in items]
    qp = (st.query_params.get("pattern") or "").strip().lower()
    default_idx = ids.index(qp) if qp in ids else 0
    choice = st.selectbox(
        "Execution pattern",
        options=ids,
        format_func=lambda i: labels.get(i, i),
        index=default_idx,
        key="studio_pattern_select",
    )
    if st.query_params.get("pattern") != choice:
        st.query_params["pattern"] = choice

    pattern = next(p for p in items if p["id"] == choice)
    st.subheader(pattern["title"])
    st.caption(f"Evidence: `{_evidence_label(pattern.get('evidence_kind'))}`")
    if pattern.get("where_seen"):
        st.info(pattern["where_seen"])
    with st.expander("Execution lifecycle", expanded=False):
        st.graphviz_chart(PATTERN_DOT.get(pattern["id"], "digraph { A -> B; }"), width="stretch")
    st.markdown(f"**Business requirement.** {pattern['business_requirement']}")
    st.markdown(f"**Why this pattern.** {pattern['why_pattern']}")
    st.markdown(f"**Framework entry point.** `{pattern['entry_point']}`")
    st.markdown("**Reusable capabilities**")
    for cap in pattern.get("reusable_capabilities", []):
        st.markdown(f"- {cap}")
    st.markdown(f"**Inheritance / composition.** {pattern['relationships']}")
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
        st.markdown(
            f"- [{ref.get('label', 'source')}]({_gh(ref['repo'], ref.get('path', ''), ref.get('ref', 'main'))})"
        )
    st.caption(
        f"Docs: {pattern.get('docs', '—')} · Tests/evidence: {pattern.get('tests_evidence', '—')} · "
        f"Evidence kind: `{pattern.get('evidence_kind', '?')}`"
    )
    _release_strip(pins)


def render_build(pins: dict) -> None:
    fixture = _build_fixture()
    prov = fixture.get("provenance") or {}
    st.markdown(
        "Build-time consumption of **P0 → G2C → A2C → AI-DLC**. Studio loads a **static** fixture aligned with "
        "the pinned A2C request example. Generation is not executed in this app."
    )
    st.caption(f"Evidence: `{_evidence_label(prov.get('evidence_kind'))}` · not a live generation run")
    for stage in fixture.get("stages", []):
        st.markdown(f"**{stage['title']}.** {stage['summary']}")

    st.subheader(fixture.get("title", "Fixture"))
    st.caption(prov.get("scaffold_note", ""))
    st.markdown(f"**Business requirement.** {fixture.get('business_requirement', '')}")

    st.markdown("**Validated request** (from pinned A2C example path)")
    st.code(json.dumps(fixture.get("request", {}), indent=2), language="json")
    st.markdown("**Local CLI (documentation only)**")
    st.code(fixture.get("cli", ""), language="bash")
    st.caption(fixture.get("cli_note", ""))

    st.markdown("**Representative project tree**")
    st.code("\n".join(fixture.get("project_tree") or []), language="text")
    st.markdown("**Generated class shell (framework extension points)**")
    st.code(fixture.get("representative_class", ""), language="python")
    st.warning(
        "The generated `_evaluate_output` that returns `1.0` is a placeholder. "
        "It is a framework extension point, not completed business logic. "
        "The application must supply acceptance criteria (valid JSON, required fields, citations) "
        "before a real deployment. Returning 1.0 accepts any parseable output."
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
        f"Provenance: A2C `{prov.get('a2c_tag')}` (`{str(prov.get('a2c_commit', ''))[:12]}…`) · "
        f"request source: `{prov.get('request_source')}` · evidence: `{prov.get('evidence_kind')}`"
    )
    st.markdown(
        "Separate offline AI-DLC evidence: open **Engineering AI-DLC** under **Agentic AI scenarios** "
        f"(recording `{prov.get('engineering_recording', '')}`)."
    )
    a2c = pins.get("a2c_framework", {})
    st.link_button(
        "A2C examples/requests at pin",
        _gh("a2c-framework", "examples/requests", a2c.get("commit", "main")),
    )
    st.link_button("A2C README at pin", _gh("a2c-framework", "", a2c.get("commit", "main")))
    _release_strip(pins)


def main() -> None:
    header(
        "E2A & A2C Developer Studio",
        "explore",
        intro="How applications consume E2A, orchestration and A2C: patterns, contracts and a static build walkthrough. "
        "No execution, no generation UI, no credentials.",
    )
    pins = _pins()
    catalog = _catalog()
    view = _sync_view()

    choice = st.radio(
        "View",
        options=list(VIEWS),
        format_func=lambda v: VIEW_LABELS[v],
        index=list(VIEWS).index(view),
        horizontal=True,
        key="studio_view_radio",
        label_visibility="collapsed",
    )
    if choice != view:
        _set_view(choice)
        st.rerun()

    if view == "tour":
        render_tour(pins)
    elif view == "capabilities":
        render_capabilities(catalog, pins)
    elif view == "patterns":
        render_patterns(pins)
    else:
        render_build(pins)


main()
