import streamlit as st

from showcase.content import FRAMEWORKS, GH, PROJECTS
from showcase.ui import header

header("Frameworks and documentation", "explore",
       intro="The four services are built on shared frameworks. The links open the repositories on GitHub. "
             "For a guided tour of how applications consume E2A and A2C contracts, open **E2A & A2C Developer Studio** from the sidebar.")
for f in FRAMEWORKS:
    with st.container(border=True):
        st.markdown(f"**{f['name']}**")
        st.write(f["what"])
        cols = st.columns(len(f["docs"]) + 1)
        cols[0].link_button("Repository", f"{GH}/{f['name']}")
        for c, (label, path) in zip(cols[1:], f["docs"]):
            c.link_button(label, f"{GH}/{path}")
st.subheader("Service repositories")
cols = st.columns(len(PROJECTS))
for c, p in zip(cols, PROJECTS):
    c.link_button(p["name"], f"{GH}/{p['name']}")
st.subheader("Engineering portfolio")
st.write("The strengths, decisions and evidence behind these services, with an evidence label on every claim.")
st.link_button("Open the engineering portfolio", "https://subhamviky.github.io/subhamviky/")
st.subheader("Agent skills by audience")
st.write("Fourteen advisory, read-only skills in the open SKILL.md format. They approve nothing and call no live system.")
for who, what, links in [
    ("Finance domain", "Check ledger integrity, review an adjustment request, tell a duplicate from a revision, explain a payment variance.",
     [("Settlement skills", "financial-settlement-platform/tree/main/skills"), ("Reconciliation skills", "payment-reconciliation-engine/tree/main/skills")]),
    ("Core architecture", "Governed agents, replay-safe execution, base-class contract, config-driven behaviour, ports and adapters, abstraction boundaries.",
     [("E2A skills", "e2a-framework/tree/main/skills"), ("A2C skills", "a2c-framework/tree/main/skills")]),
    ("Platform architecture", "Enterprise-to-cloud mapping, non-functional-first sequence, release gate and evidence.",
     [("E2A skills", "e2a-framework/tree/main/skills")]),
]:
    with st.container(border=True):
        st.markdown(f"**{who}**")
        st.write(what)
        for c, (label, path) in zip(st.columns(len(links) + 1), links):
            c.link_button(label, f"{GH}/{path}")
st.caption("Evidence: proposed behaviour, advice unvalidated. A first activation check (two runs per prompt, one host and model) "
           "loaded the intended skill for all 14 positive prompts; it missed one adversarial prompt, where the assistant refused safely without the skill.")
st.subheader("Run it yourself")
st.code("pip install -r requirements.txt\nstreamlit run app.py", language="bash")
st.caption("Needs Python 3.10 or newer and one package, Streamlit. No account, database or network access.")
