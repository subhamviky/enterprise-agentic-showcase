import streamlit as st

from showcase.content import ARCH_DOT, PROJECTS, GH
from showcase.ui import header

header("Enterprise Agentic Showcase", "explore",
       intro="A guided tour of four finance services and the frameworks they are built on. It shows what they do "
             "and why they are built the way they are. Everything on these pages is recorded from real runs on "
             "synthetic data, so it works with no cloud account.")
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
st.subheader("Where to go next")
st.page_link("showcase/views/workflows.py", label="Financial workflows: follow one order to a closed exception")
st.page_link("showcase/views/agentic.py", label="Agentic AI scenarios: what the assistant does and refuses")
st.page_link("showcase/views/governance.py", label="Governance and reliability: why it can be trusted")
st.page_link("showcase/views/frameworks.py", label="Frameworks and documentation")
