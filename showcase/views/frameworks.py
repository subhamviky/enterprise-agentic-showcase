import streamlit as st

from showcase.content import FRAMEWORKS, GH, PROJECTS
from showcase.ui import header

header("Frameworks and documentation", "explore",
       intro="The four services are built on shared frameworks. The links open the repositories on GitHub.")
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
st.subheader("Run it yourself")
st.code("pip install -r requirements.txt\nstreamlit run app.py", language="bash")
st.caption("Needs Python 3.10 or newer and one package, Streamlit. No account, database or network access.")
