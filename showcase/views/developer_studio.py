"""Agent Framework Studio (E2A and A2C) — read-only guided tour.

Four views (tour / capabilities / patterns / build). Data-driven fixtures only.
No runtime framework imports, no network calls at render, no generation UI.
"""
from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from showcase.studio_evidence import EVIDENCE, evidence_url, github_url as _gh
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
FAMILY_COLORS = {"E2A": "blue", "E2A orchestration": "violet", "A2C": "green"}
EVIDENCE_BADGES = {
    "source-inspected": ("blue", "Source inspected"),
    "offline-test": ("green", "Tested offline"),
    "emulator": ("violet", "Emulator tested"),
    "recorded-cloud": ("orange", "Cloud recording"),
    "recording": ("orange", "Offline recording"),
    "illustrative": ("gray", "Illustrative"),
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
    st.markdown(" ".join(_evidence_badge(atom) for atom in atoms))


def _evidence_badge(atom: str) -> str:
    color, label = EVIDENCE_BADGES[atom]
    return f":{color}-badge[{label}]"


def _evidence_key() -> None:
    with st.expander("How to read the evidence labels", expanded=False):
        for key, meaning in EVIDENCE.items():
            st.markdown(f"{_evidence_badge(key)} {meaning}")


def _links(refs: list[dict]) -> None:
    for ref in refs:
        label = ref["label"]
        if ref["repo"] == "enterprise-agentic-showcase" and not ref.get("ref") and "(main)" not in label:
            label = f"{label} (Showcase main)"
        st.markdown(f"[{label}]({evidence_url(ref)}) · {_evidence_badge(ref['evidence_kind'])}")


def _current_reuse() -> None:
    """Current release adoption is separate from the immutable Studio catalog."""
    current = _load_json("current_reuse.json")
    releases = current["releases"]
    st.subheader("Current shared framework capabilities")
    st.caption(
        f"Checked {current['checked_at']}: E2A {releases['e2a']} · "
        f"orchestration {releases['orchestration']} · managed providers {releases['managed_providers']}. "
        f"Adapter package {releases['adapter_package']}; Java packages {releases['java_packages']}."
    )
    st.caption(current["scope"])
    st.markdown(f"[Canonical compatibility guide]({current['compatibility_url']})")
    with st.expander("How the reusable techniques are applied"):
        for capability in current["capabilities"]:
            st.markdown(f"**{capability['title']} — {capability['technique']}**")
            st.write(capability["description"])
            st.caption(capability["consumers"])
            st.markdown(f"[Released source]({capability['source']})")
            for item in capability["evidence"]:
                st.markdown(f"[{item['label']}]({item['url']})")


def _release_strip(pins: dict) -> None:
    e2a = pins.get("e2a_framework", {})
    a2c = pins.get("a2c_framework", {})
    orch = pins.get("e2a_orchestration", {})
    managed = pins.get("e2a_managed_providers", {})
    with st.expander("Verified Studio source snapshot (historical)", expanded=False):
        st.caption(f"Snapshot dated {pins.get('generated_at', 'unknown')}; not the current release matrix.")
        st.caption(
            f"E2A `{e2a.get('tag', '?')}` (`{str(e2a.get('commit', ''))[:12]}…`) · "
            f"orchestration `{orch.get('version', '?')}` (`{str(orch.get('commit', ''))[:12]}…`) · "
            f"A2C `{a2c.get('tag', '?')}` (`{str(a2c.get('commit', ''))[:12]}…`) · "
            f"managed providers `{managed.get('version', '?')}` (`{str(managed.get('commit', ''))[:12]}…`)"
        )
        st.caption(pins.get("compatibility_note") or pins.get("notes", ""))
        for pin in (e2a, orch, a2c, managed):
            repo = pin["repo"].removeprefix("subhamviky/")
            st.markdown(f"- [{repo} manifest at pin]({_gh(repo, 'pyproject.toml', pin['commit'])})")


TOUR_DOT = """
digraph family {
  rankdir=TB;
  graph [nodesep=0.22, ranksep=0.32, pad=0.08];
  node [shape=box, style="rounded,filled", fillcolor="#eef5ff", color="#6483ad", fontcolor="#162b48", fontsize=12, margin="0.10,0.06"];
  edge [fontsize=10, arrowsize=0.7, color="#6f8199", fontcolor="#6f8199"];
  build [label="Build time\nP0 · G2C · A2C · AI-DLC", fillcolor="#e1f5ef", color="#549583"];
  app [label="Application\nDomain code · configuration · tests"];
  core [label="E2A core\nRuntime contracts and governance"];
  adaptive [label="Optional\ne2a-orchestration", fillcolor="#f0eafe", color="#8b73b6"];
  bindings [label="Optional\nManaged-provider bindings", fillcolor="#f0eafe", color="#8b73b6"];
  external [label="External integrations\nModels · APIs · stores"];
  build -> app [label="scaffolds and verifies"];
  app -> core [label="extends contracts"];
  app -> adaptive [label="composes"];
  app -> bindings [label="configures"];
  {rank=same; adaptive; core; bindings;}
  adaptive -> core [label="reuses core", constraint=false];
  bindings -> core [label="implements ports", constraint=false];
  bindings -> external [label="calls providers"];
  app -> external [label="tools and adapters", style=dashed];
}
"""

DIAGRAM_DEFAULT_WIDTH = 1080

PATTERN_DOT = {
    "llm-only": "digraph { rankdir=LR; Request -> Model -> Answer; }",
    "deterministic": "digraph { rankdir=LR; Request -> Capability -> Result; }",
    "adaptive": "digraph { rankdir=LR; Question -> AdaptiveEvidenceAgent -> ScopedRead -> Propose; }",
    "specialist": "digraph { rankdir=LR; Parent -> LogicalRead -> Specialist -> Evidence; }",
    "governed-workflow": 'digraph { Proposal -> Authorize -> BaseWorkflow -> Confirm; Approval -> Authorize [label="when policy requires"]; }',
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
    with st.container(border=True):
        st.subheader("How the frameworks fit")
        width = st.slider(
            "Diagram width", min_value=280, max_value=DIAGRAM_DEFAULT_WIDTH,
            value=DIAGRAM_DEFAULT_WIDTH, step=20, format="%d px", key="studio_diagram_width",
            help="The diagram scales down when the screen is narrower than the selected width.",
        )
        st.graphviz_chart(TOUR_DOT, width=width)
        st.caption("E2A provides contracts for identity, approval and idempotency. Each application configures the controls its workload requires.")
        st.caption("Build-time tools can generate scaffolds. Applications supply their own domain logic, configuration and tests.")

    st.subheader("Choose a starting point")
    for column, (heading, detail, label, key, view) in zip(st.columns(3), (
        ("Hiring and review", "Follow a business requirement through a governed execution pattern.",
         "Open Patterns", "jump_patterns_lead", "patterns"),
        ("Architecture", "Compare framework contracts, ownership and extension points.",
         "Open Capabilities", "jump_caps_arch", "capabilities"),
        ("Engineering", "Inspect a generated project and its verified request.",
         "Open Build", "jump_build_eng", "build"),
    )):
        with column, st.container(border=True):
            st.markdown(f"**{heading}**")
            st.write(detail)
            if st.button(label, key=key, type="primary"):
                _open_view(view)

    st.subheader("What this demonstrates")
    for item in _demonstrates()["items"]:
        with st.container(border=True):
            st.write(item["claim"])
            _links(item["evidence_refs"])
            if st.button(item["label"], key=f"demo_{item['id']}"):
                _open_view(item["view"], q=item.get("catalog_ref"))

    st.info("Follow the adaptive pattern through the finance replay, then explore Dispatcher under Capabilities.",
            icon=":material/route:")
    st.link_button("Open Finance GenAI Assistant replay", "/finance-assistant?tab=adaptive")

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
            "- **AI-DLC** — multi-step engineering assistance under the same style of gates, replayed offline here.\n"
            "- **aidlc-verify** — after the build, the same checks on every pull request, whoever wrote it "
            "(a person, `aidlc-change` or a managed coding agent); released in A2C v1.10.0."
        )
    with st.expander("Architecture in text", expanded=False):
        st.code(
            "Build-time:  AI-DLC can coordinate P0, G2C and A2C to produce application scaffolds and tests\n"
            "Change:      any pull request (person, aidlc-change, coding agent) → aidlc-verify gate + the tests\n"
            "Runtime:     RequestContext → agents / adaptive evidence → (optional) Dispatcher + BaseWorkflow\n"
            "Controls:    hosts bind policy, identity, budgets and applicable outcome checks",
            language="text",
        )
    with st.expander("When to use which pattern", expanded=False):
        st.markdown("**LLM-only** — one model call, no tools.")
        st.markdown("**Adaptive evidence** — the model may request scoped reads, then propose.")
        st.markdown("**Governed workflow** — trusted code authorizes and executes the proposal. Where required, approval is bound to the exact action.")
        st.caption("Deterministic and specialist-delegation patterns sit between these. Open Patterns for all five.")
    with st.expander("What this page does not claim", expanded=False):
        st.markdown(
            "- Not a production load or a joint product matrix.\n"
            "- Not a generation UI. Build loads a static fixture.\n"
            "- Not live framework execution."
        )
    _release_strip(pins)


def render_capabilities(catalog: dict, pins: dict) -> None:
    st.subheader("Capability catalog")
    entries = [e for g in catalog.get("groups", []) for e in g.get("entries", [])]
    q_param = (st.query_params.get("q") or "").strip()
    if q_param and st.session_state.get("_studio_q_applied") != q_param:
        st.session_state["studio_cap_search"] = q_param
        st.session_state["_studio_q_applied"] = q_param
    categories = ["All"] + sorted({e.get("category") or "other" for e in entries})
    with st.container(border=True):
        search, group_filter, owner = st.columns([2, 1, 1])
        query = search.text_input("Search capabilities", placeholder="Dispatcher, approval, budget…", key="studio_cap_search")
        category = group_filter.selectbox("Category", categories, key="studio_cap_category")
        family = owner.selectbox("Framework", list(FAMILIES), key="studio_cap_family")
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
                owner = item["family"]
                color = FAMILY_COLORS.get(owner, "gray")
                st.markdown(f":{color}-badge[{owner}] · Package `{item['package']}`")
                if item.get("use_when"):
                    st.markdown(f"**Use when:** {item['use_when']}")
                if item.get("avoid_when"):
                    st.markdown(f"**Avoid when:** {item['avoid_when']}")
                if item.get("relationship"):
                    st.caption(f"Extension / relationship: {item['relationship']}")
                if item.get("limitations"):
                    st.caption(f"Limitations: {item['limitations']}")
                src = item["source"]
                source_url = _gh(src["repo"], src["path"], src["ref"])
                st.markdown(f"[Source at pin]({source_url})")
                docs_url = item.get("docs_url")
                if docs_url and docs_url != source_url:
                    st.markdown(f"[Docs at pin]({docs_url})")
                _links([ref for ref in item.get("evidence_refs", []) if evidence_url(ref) != source_url])
    _release_strip(pins)


def render_patterns(pins: dict) -> None:
    data = _patterns()
    st.subheader("Choose an execution pattern")
    items = data.get("patterns", [])
    rows = [
        {
            "Pattern": item["title"],
            "When to use": item.get("summary") or item.get("why_pattern", ""),
            "Material write": "yes" if item["id"] == "governed-workflow" else "no",
        }
        for item in items
    ]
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
    with st.expander("Compare all five patterns"):
        st.table(rows)
    pattern = next(p for p in items if p["id"] == choice)
    st.subheader(pattern["title"])
    _chips(pattern.get("evidence_kind"))
    if pattern.get("where_seen"):
        st.info(pattern["where_seen"], icon=":material/info:")
    replay = pattern.get("replay") or {}
    if replay.get("tab"):
        st.link_button(
            f"See it in action: {replay.get('label', 'Open')}",
            f"{replay['page']}?tab={replay['tab']}",
            type="primary",
        )
    elif replay.get("page") == "/payments-reconciliation":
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
    with c1, st.container(border=True):
        st.markdown(":blue-badge[Framework owns]")
        st.markdown(pattern["relationships"])
    with c2, st.container(border=True):
        st.markdown(":violet-badge[Application owns]")
        st.markdown(pattern["application_owns"])
    st.info(f"**Enterprise controls.** {pattern['controls']}", icon=":material/verified_user:")
    st.markdown("**Deliberately not used**")
    for x in pattern.get("not_used", []):
        st.markdown(f"- {x}")
    st.markdown("**Source and evidence**")
    _links(pattern.get("source_refs", []))
    _release_strip(pins)


def render_build(pins: dict) -> None:
    fixture = _build_fixture()
    prov = fixture.get("provenance") or {}
    st.subheader(fixture["title"])
    st.info("Explore an offline scaffold produced by P0, G2C and A2C. Commands are shown for local use.", icon=":material/terminal:")
    _chips(prov.get("evidence_kind"))
    with st.expander("Build stages"):
        for stage in fixture["stages"]:
            st.markdown(f"**{stage['title']}.** {stage['summary']}")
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
    st.markdown("#### Inspect the scaffold")
    with st.expander("Validated request and local CLI"):
        st.code(json.dumps(fixture["request"], indent=2), language="json")
        st.code(fixture["cli"], language="bash")
        st.caption(fixture["cli_note"])
    with st.expander("Representative project tree", expanded=True):
        st.code("\n".join(fixture["project_tree"]), language="text")
    with st.expander("Generated class and extension points"):
        st.code(fixture["representative_class"], language="python")
    st.warning(
        "The generator provides the class shell, the hook names and a placeholder `_evaluate_output` that returns `1.0`. "
        "The application must add acceptance criteria (valid JSON, required fields, citations). "
        "Returning 1.0 accepts any parseable output. It is not completed business logic."
    )
    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        st.markdown(":blue-badge[Framework-owned]")
        for x in fixture.get("framework_owns", []):
            st.markdown(f"- {x}")
    with c2, st.container(border=True):
        st.markdown(":violet-badge[Application-owned]")
        for x in fixture.get("application_owns", []):
            st.markdown(f"- {x}")
    st.markdown(
        "The image-py-service scaffold is a verified generation example. "
        "It is not the Finance GenAI Assistant. The assistant is a completed application that consumes the same contracts."
    )
    a2c = pins.get("a2c_framework", {})
    st.link_button("Exact request at pin", _gh("a2c-framework", "examples/requests/python-gcp-service.json", a2c["commit"]))
    st.link_button("A2C examples/requests at pin", _gh("a2c-framework", "examples/requests", a2c["commit"], directory=True))
    st.link_button("A2C README at pin", _gh("a2c-framework", "README.md", a2c["commit"]))
    _release_strip(pins)


def main() -> None:
    header(
        "Agent Framework Studio",
        "explore",
        intro="Explore framework contracts, compare execution choices, and inspect a verified scaffold.",
    )
    pins = _pins()
    catalog = _catalog()
    raw = (st.query_params.get("view") or "tour").strip().lower()
    view = raw if raw in VIEWS else "tour"
    if st.session_state.get("studio_view_radio") != view:
        st.session_state["studio_view_radio"] = view
    with st.container(border=True):
        st.radio(
            "Explore Studio",
            options=list(VIEWS),
            format_func=lambda v: VIEW_LABELS[v],
            horizontal=True,
            key="studio_view_radio",
            on_change=_on_view_change,
        )
    view = st.session_state["studio_view_radio"]
    if view != "capabilities":
        _clear_applied_search()
    if view == "tour":
        _current_reuse()
        render_tour(pins)
    elif view == "capabilities":
        render_capabilities(catalog, pins)
    elif view == "patterns":
        render_patterns(pins)
    else:
        render_build(pins)
    _evidence_key()


main()
