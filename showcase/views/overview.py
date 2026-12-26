import pandas as pd
import streamlit as st

from showcase.content import (ARCH_DOT, DOCS_URL, EVIDENCE_KINDS, GH, JOURNEY, PORTFOLIO_URL, POSITIONING,
                              PROFESSIONAL_AGENTIC_AI_WORK, PROJECTS, ROLE_PATHS)
from showcase.ui import header

header("Enterprise Agentic Showcase", "explore")
st.markdown(f"**Subham Gupta** · 13+ years of enterprise platform engineering on a charges and settlement platform.  \n"
            f"**Professional Agentic AI work:** {PROFESSIONAL_AGENTIC_AI_WORK}  \n"
            f"**Positioning:** {POSITIONING}")
st.caption("This showcase is separate from that professional work: independent engineering with synthetic data, "
           f"not a production AI deployment. [E2A Framework Docs]({DOCS_URL}) · [Engineering portfolio]({PORTFOLIO_URL})")

st.subheader("Start here")
st.markdown("**Choose a path by role.** All three start from the same enterprise platform experience. "
            "Pick one, or read on for the whole picture.")
for col, path in zip(st.columns(3), ROLE_PATHS):
    with col.container(border=True, height="stretch"):
        st.markdown(f"**{path['role']}**")
        st.write(path["why"])
        st.page_link(path["page"], label=path["label"], icon=":material/arrow_forward:")
        st.page_link(path["also"][0], label=path["also"][1])
        for target, label in path.get("more", []):
            st.page_link(target, label=label)

st.subheader("What this is")
st.markdown("""
**The problem.** In finance operations, money must move once and balance, a difference between two sets of records
must be found and explained, and a change must be approved by an accountable person. Adding an AI assistant to that
work only helps if those guarantees still hold.

**What these projects demonstrate.** Four small services built to test exactly that: a settlement ledger that applies
each request once, a reconciliation engine that turns mismatches into exceptions, an order-to-cash flow with a bounded
agent, and an assistant that investigates and proposes but can only change anything through a second person.

**How this relates to my background.** I have spent years on enterprise transaction systems where these
responsibilities were the job. The question behind this work is which of them carry over to cloud-native services and
to AI agents, and where they stop. These applications are selected demonstrations of transferable principles, not
copies of any product.
""")
st.caption("Each page is labelled: Explore (static content), Replay (recorded output) or Live (runs on your machine).")
st.warning("All data is synthetic. The 14-step workflow run is real deployed services; the assistant scenarios use "
           "stand-in services and a simulated model, not a live one.", icon=":material/info:")
with st.expander("What exactly is real here?"):
    st.table(pd.DataFrame(EVIDENCE_KINDS, columns=["Content", "What it is", "What it is not"]))
    st.caption("All data is synthetic. These are independent implementations and non-production runs; production "
               "scale, cost and operations are not claimed.")
st.subheader("How the pieces fit")
st.graphviz_chart(ARCH_DOT, width="stretch")
st.caption("Solid arrows move data or money. Dashed arrows are read-only. The assistant has a single write path, "
           "and it passes through a second person.")
st.subheader("The four services")
cols = st.columns(2)
for col, p in zip(cols * 2, PROJECTS):
    with col.container(border=True):
        st.markdown(f"**{p['name']}** · {p['role']}")
        st.write(p["what"])
        st.caption(" · ".join(p["shows"]))
        st.link_button("Source", f"{GH}/{p['name']}")
st.subheader("Where this comes from")
st.write("An enterprise logistics-finance process, in generic terms, and where each stage shows up in the "
         "demonstrations. The mapping shows which principles carry over, not that the applications replicate any "
         "platform. Freight execution, for one, is not built here.")
st.dataframe(pd.DataFrame(JOURNEY, columns=["Stage", "Principle", "Where it is exercised", "Status here"]),
             hide_index=True, width="stretch")
st.link_button("Read the architecture journey (6 documents)",
               f"{GH}/e2a-framework/blob/main/docs/architecture-journey/README.md")
st.subheader("Where to go next")
st.markdown("**By page**")
st.page_link("showcase/views/concrete_agents.py", label="Agent patterns: MCP, RAG, A2A")
st.page_link("showcase/views/workflows.py", label="Payments and reconciliation: follow one order to a closed exception")
st.page_link("showcase/views/agentic.py", label="Finance AI assistant: what it does and refuses")
st.page_link("showcase/views/developer_studio.py", label="Agent Framework Studio")
st.page_link("showcase/views/agentic.py", label="Finance GenAI Assistant — Interactive Replay")
st.page_link("showcase/views/governance.py", label="Guardrails and controls: why it can be trusted")
st.page_link("showcase/views/managed_providers.py", label="Managed AI providers: offerings per kind of AI call, and the models × clouds matrix")
st.page_link("showcase/views/algorithms.py", label="Capability-oriented algorithms: business questions answered live")
st.page_link("showcase/views/frameworks.py", label="Docs, repos and skills")
