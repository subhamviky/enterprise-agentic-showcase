"""E2A & A2C Developer Studio — read-only guided tour.

One page, four views (tour / capabilities / patterns / build).
Bound to an allowlisted `view` query parameter. No runtime framework imports,
no network calls at render, no credentials or visitor state.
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


def _sync_view() -> str:
    """Keep widget state and URL in agreement; unknown values fall back to tour."""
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
    st.caption(
        f"Verified release set · E2A `{e2a.get('tag', '?')}` "
        f"(`{e2a.get('commit', '')[:12]}…`) · "
        f"A2C `{a2c.get('tag', '?')}` · "
        f"orchestration `{orch.get('version', '?')}` · "
        f"pins dated {pins.get('generated_at', '?')}"
    )


def _gh(repo: str, path: str = "", ref: str = "main") -> str:
    base = f"https://github.com/subhamviky/{repo}"
    if path:
        return f"{base}/blob/{ref}/{path}"
    return base


def render_tour(pins: dict) -> None:
    st.markdown(
        "This page is a **read-only guided tour** of how applications consume "
        "the E2A runtime and A2C generation contracts. It explains consumption, "
        "not execution. Nothing here imports the frameworks or calls a model."
    )
    st.markdown(
        "Primary visitor: a recruiter or hiring leader skimming for two minutes. "
        "Secondary: an architect or engineer following one business need through "
        "contracts, extension points, tests and evidence."
    )

    st.subheader("What this studio is")
    st.markdown(
        "- One page, four views (Tour · Capabilities · Patterns · Build)\n"
        "- Data-driven catalog of verified symbols only\n"
        "- Pinned to concrete release tags and commits\n"
        "- No runtime imports of E2A or A2C, no generation UI, no credentials"
    )

    st.subheader("How to use it")
    st.markdown(
        "1. Stay on **Tour** for the 2-minute recruiter skim.\n"
        "2. Switch to **Capabilities** for the curated symbol catalog.\n"
        "3. Use **Patterns** for how the showcase itself consumes the frameworks.\n"
        "4. Use **Build** for offline A2C request shape and evidence pointers."
    )

    st.subheader("Evidence policy")
    st.markdown(
        "Every claim on this page is either **source-inspected** at the pinned commit "
        "or backed by an **offline-test** already present in the showcase. "
        "Symbols that could not be verified are listed under intentionally omitted."
    )
    _release_strip(pins)


def render_capabilities(catalog: dict, pins: dict) -> None:
    st.markdown(
        "Curated, allowlisted symbols only. Each entry is verified against the pinned "
        "release. Nothing here is imported at runtime by this page."
    )
    if catalog.get("evidence_note"):
        st.caption(catalog["evidence_note"])

    groups = catalog.get("groups", [])
    for group in groups:
        st.subheader(group.get("title", group.get("id", "Group")))
        for item in group.get("entries", []):
            title = item.get("title") or item.get("symbol") or "?"
            symbol = item.get("symbol") or title
            with st.expander(f"{symbol} — {item.get('plain_purpose', '')[:120]}", expanded=False):
                if item.get("plain_purpose"):
                    st.markdown(item["plain_purpose"])
                cols = st.columns(3)
                cols[0].markdown(f"**Family:** `{item.get('family', '?')}`")
                cols[1].markdown(f"**Package:** `{item.get('package', '?')}`")
                cols[2].markdown(f"**Evidence:** `{item.get('evidence_kind', '?')}`")
                if item.get("use_when"):
                    st.markdown(f"**Use when:** {item['use_when']}")
                if item.get("avoid_when"):
                    st.markdown(f"**Avoid when:** {item['avoid_when']}")
                if item.get("relationship"):
                    st.caption(f"Relationship: {item['relationship']}")
                if item.get("limitations"):
                    st.caption(f"Limitations: {item['limitations']}")
                src = item.get("source") or {}
                if src.get("path"):
                    repo = src.get("repo") or (
                        "e2a-framework" if "e2a" in (item.get("package") or "").lower() else "a2c-framework"
                    )
                    ref = src.get("ref") or pins.get("e2a_framework", {}).get("commit") or pins.get("a2c_framework", {}).get("commit") or "main"
                    st.markdown(f"[Source at pin]({_gh(repo, src['path'], ref)})")

    omitted = catalog.get("intentionally_omitted", [])
    if omitted:
        st.subheader("Intentionally omitted")
        st.caption(
            "These names appeared in earlier drafts or external docs but were not "
            "verified at the pinned commits. They are excluded so the catalog does not overclaim."
        )
        for row in omitted:
            candidate = row.get("candidate") or row.get("symbol") or "?"
            st.markdown(f"- `{candidate}` — {row.get('reason', '')}")
    _release_strip(pins)


def render_patterns(pins: dict) -> None:
    st.markdown(
        "How **this showcase** consumes E2A and A2C contracts. Patterns are drawn from "
        "existing pages and the engineering recording; they are not new execution paths."
    )

    st.subheader("Request context and turn budget")
    st.markdown(
        "Live and recorded flows construct a `RequestContext` and respect a `TurnBudget`. "
        "Approval gates use `verify_approval` before side-effecting steps."
    )

    st.subheader("Capability registry and delegates")
    st.markdown(
        "Agents register capabilities; `LocalAgentDelegate` and routing stay inside the "
        "existing live/recorded paths. This studio only describes the contracts."
    )

    st.subheader("A2C generation contract (offline)")
    st.markdown(
        "A2C offline template mode produces deterministic scaffolding from a structured "
        "request. The showcase does not run generation on this page; see Build for the "
        "request shape and links to pinned examples."
    )

    st.subheader("Where to look next")
    st.markdown(
        "- **Agentic AI scenarios** → Engineering AI-DLC tab (replay)\n"
        "- **Frameworks and docs** page for package pins and links\n"
        "- Repository tests under `tests/` for offline assertions"
    )
    _release_strip(pins)


def render_build(pins: dict) -> None:
    st.markdown(
        "Build-time consumption of A2C. This view shows a static request shape and "
        "pointers to offline evidence. No generation runs here."
    )

    st.subheader("Existing engineering recording")
    st.markdown("Open the **Engineering AI-DLC** tab under **Agentic AI scenarios** in the sidebar (replay only).")

    st.subheader("Static example of a minimal request shape")
    st.markdown(
        "A2C accepts structured requests (see `examples/requests/` in a2c-framework). "
        "A minimal illustrative shape (fields must match the schema at the pinned tag; "
        "do not invent flags):"
    )
    st.code(
        """
{
  "tenant_id": "ci",
  "context": {
    "source": "inline",
    "project_name": "example-agent-service",
    "runtime": "python",
    "platform": "gcp"
  },
  "harness": {
    "generator_type": "e2a_inherited",
    "agent_name": "ExampleAgent",
    "output_path": "generated/"
  },
  "a2c_sdlc": {
    "enabled": true,
    "project_type": "FastAPI Microservice",
    "mandatory_nfrs": ["Idempotency", "Observability"]
  }
}
""".strip(),
        language="json",
    )
    st.caption(
        "Offline template mode in A2C is deterministic and does not require model credentials. "
        "A full byte-identical fixture export is not shipped in this S1 page; use the pinned "
        "A2C examples and the existing engineering recording instead. "
        f"A2C pin: `{pins.get('a2c_framework', {}).get('tag')}` "
        f"(`{pins.get('a2c_framework', {}).get('commit', '')[:12]}…`)."
    )
    st.link_button(
        "A2C examples at pinned commit",
        _gh("a2c-framework", "examples/requests", pins["a2c_framework"]["commit"]),
    )
    st.link_button(
        "A2C README",
        _gh("a2c-framework", "", pins["a2c_framework"]["commit"]),
    )
    _release_strip(pins)


def main() -> None:
    header(
        "E2A & A2C Developer Studio",
        "explore",
        intro="Read-only guided tour of framework contracts, patterns and build-time consumption. "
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
