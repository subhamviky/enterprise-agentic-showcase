"""Managed AI providers: what each managed AI service offers per kind of AI call, and what E2A keeps around it.

Read from pinned copies of e2a-managed-providers (see showcase/providers.py): the provider profiles,
the Capability enum and the models x clouds matrix. Nothing is called.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from showcase import providers as pv
from showcase.ui import header

header("Managed AI providers", "explore",
       intro="Which managed AI services a governed agent can use, for each kind of AI call, and what E2A keeps "
             "around them. Start from the kind of call a business needs, then compare the providers' offerings.")
src = pv.source()
st.caption(f"Read from e2a-managed-providers at [{src['commit'][:7]}]({pv.GH}/tree/{src['commit']}): six provider "
           "profiles, the Capability enum and the models × clouds matrix, pinned copies checked against that "
           "commit. Nothing on this page calls a provider. " + pv.EVIDENCE)

PROFILES = pv.profiles()
LABELS = {name: p["label"] for name, p in PROFILES.items()}

# ---------------------------------------------------------------------------- overview matrix
st.subheader("Coverage at a glance")
st.markdown("Each row is a kind of AI call; each column a provider profile. **Managed · n/m** means the profile "
            "declares n of the tier's m managed capabilities; **E2A's own** means E2A's implementation serves "
            "that tier for the profile. In every case E2A keeps the guarantees listed for the tier.")
grid = pd.DataFrame([{"Kind of AI call": t["name"], **{PROFILES[n]["short"]: c for n, c in pv.coverage(t).items()}}
                     for t in pv.TIERS])
st.dataframe(grid, hide_index=True, width="stretch",
             column_config={"Kind of AI call": st.column_config.TextColumn(width="medium")})

by_capability, by_provider, matrix, decide = st.tabs(
    ["By kind of AI call", "By provider", "Models × clouds matrix", "How E2A decides"])

# ---------------------------------------------------------------------------- by capability
with by_capability:
    ids = [t["id"] for t in pv.TIERS]
    wanted = st.query_params.get("tier")
    default = wanted if wanted in ids else "rag"
    chosen = st.pills("Kind of AI call", ids, default=default, key="mp_tier",
                      format_func=lambda i: pv.tier(i)["name"]) or default
    t = pv.tier(chosen)
    st.markdown(f"#### {t['name']}")
    st.markdown(f"**When a business needs it:** {t['question']}")
    keeps, replaces = st.columns(2)
    with keeps.container(border=True):
        st.markdown("**E2A keeps**")
        st.write(t["keeps"])
    with replaces.container(border=True):
        st.markdown("**A managed service supplies**")
        st.write(t["replaces"])
    st.caption(f"Disposition from the [core design]({pv.pinned_url('docs/design/core/E2A_MANAGED_PROVIDERS_CORE_DESIGN.md')}), "
               f"Sections {t['section']}.")

    st.markdown("**Each provider's offering for this kind of call**")
    caps = pv.capabilities()
    rows = []
    for name, p in PROFILES.items():
        o = pv.offering(p, t)
        rows.append({
            "Provider": p["label"], "Cloud": p["cloud"].upper(), "Hosting pattern": p["pattern"],
            "Managed capabilities declared": ", ".join(o["features"]) or "none: E2A's own",
            "Bound classes (seam: class)": "; ".join(f"{s}: {c}" for s, c in o["classes"].items()) or "—",
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    with st.expander("The capabilities in this tier"):
        st.dataframe(pd.DataFrame([{"Capability": f, "Group": caps[f]["group"], "Note": caps[f]["note"] or "—",
                                    "Profiles declaring it": sum(f in p.get("features", []) for p in PROFILES.values())}
                                   for f in t["features"]]), hide_index=True, width="stretch")
    if t["figure"]:
        st.image(pv.raw_url(t["figure"]), caption=f"From the provider design series: {t['figure'].rsplit('/', 1)[1]}")

# ---------------------------------------------------------------------------- by provider
with by_provider:
    names = list(PROFILES)
    wanted = st.query_params.get("profile")
    name = st.selectbox("Provider profile", names, index=names.index(wanted) if wanted in names else 0,
                        format_func=LABELS.get, key="mp_profile")
    p = PROFILES[name]
    st.markdown(f"#### {p['label']}")
    st.markdown(f"**Model family:** {p['family']} · **Cloud:** {p['cloud'].upper()} (extends E2A's "
                f"`{p.get('extends', '—')}` cloud profile) · **Hosting pattern:** {p['pattern']}")
    st.write(p["description"])
    st.markdown(f"**Evidence:** {pv.EVIDENCE}")
    if "live" in p:
        st.markdown(f"**{p['live'][0]}** [Report]({pv.pinned_url(p['live'][1])})")
    st.markdown(f"[Provider design document]({pv.pinned_url(p['doc'])}) · "
                f"[Profile file `{name}.yaml`]({p['file']['url']})")
    left, right = st.columns(2)
    with left:
        st.markdown("**Kinds of AI call served by managed services**")
        st.dataframe(pd.DataFrame([{"Kind of AI call": t["name"], "Offering": pv.coverage(t)[name]}
                                   for t in pv.TIERS]), hide_index=True, width="stretch")
    with right:
        st.markdown("**Seams bound by the profile**")
        st.dataframe(pd.DataFrame([{"Seam": s, "Class": pv.bound_class(c)} for s, c in p["bindings"].items()]),
                     hide_index=True, width="stretch")
    st.image(pv.raw_url(p["hld"]), caption=f"High-level design: {p['label']}")

# ---------------------------------------------------------------------------- models x clouds
with matrix:
    st.markdown("Which model family runs on which cloud, through which hosting pattern, and how an E2A service "
                "reaches each one. From the pinned [models × clouds matrix]"
                f"({pv.pinned_url('docs/design/matrix/MODEL_CLOUD_MATRIX.md')}).")
    st.image(pv.raw_url("docs/design/matrix/images/01_matrix.png"), caption="Model family × cloud")
    st.markdown(pv.matrix_section("### 3.1 Every combination, with its document"), unsafe_allow_html=True)
    st.markdown("**Reading the matrix**")
    st.markdown(pv.matrix_section("### 3.2 Reading the matrix"))
    st.markdown("**What each cloud contributes around the model**")
    st.markdown(pv.matrix_section("## 5. What each cloud contributes around the model"), unsafe_allow_html=True)

# ---------------------------------------------------------------------------- dispositions
with decide:
    st.markdown("For every E2A responsibility, a managed service is used only where it supplies the guarantee. "
                "The core design decides each one with five dispositions and a replacement gate.")
    st.table(pd.DataFrame([
        {"Disposition": "RETAIN", "Rule": "No managed service supplies the enterprise guarantee",
         "Result": "E2A's template method or port stays authoritative"},
        {"Disposition": "REPLACE", "Rule": "A managed service supplies the capability and every point of the gate",
         "Result": "Bind the managed service to the seam directly; remove E2A's duplicate"},
        {"Disposition": "EXTEND", "Rule": "A managed service does the work but not the full guarantee",
         "Result": "Managed execution, surrounded by E2A policy, state, outcome or confirmation"},
        {"Disposition": "ADAPT", "Rule": "Only a format or protocol translation is needed",
         "Result": "A thin codec or client adapter, with no business logic"},
        {"Disposition": "COMPOSE", "Rule": "The responsibility spans the model provider, the cloud and E2A",
         "Result": "One seam, with each owner's part named"},
    ]).set_index("Disposition"))
    st.markdown("**Evidence labels used in the provider documents**")
    st.table(pd.DataFrame([
        {"Label": "Implemented", "Meaning": "In the repositories and exercised by their tests (contract suites, "
         "emulators, offline replay of real SDK traffic); not proof of a provider's production behaviour"},
        {"Label": "E2A contract", "Meaning": "The E2A port exists with a contract suite; the provider binding is "
         "described, not implemented"},
        {"Label": "Documented", "Meaning": "The provider's own documentation describes it (source and date in the "
         "provider document); not implemented here"},
        {"Label": "To validate", "Meaning": "Logically sound but not stated by the provider as supported; confirm "
         "with the provider before use"},
    ]).set_index("Label"))
    st.caption(f"From the [core design]({pv.pinned_url('docs/design/core/E2A_MANAGED_PROVIDERS_CORE_DESIGN.md')}), "
               "Sections 1.3, 2.2 and 2.3.")
