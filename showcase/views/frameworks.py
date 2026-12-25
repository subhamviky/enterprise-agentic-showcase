import streamlit as st

from showcase.content import DOCS_URL, FRAMEWORKS, GH, PROJECTS
from showcase.ui import header

FRAMEWORK_BADGES = {
    "e2a-framework": ":blue-badge[Governed runtime]",
    "e2a-orchestration": ":orange-badge[Adaptive evidence loop]",
    "a2c-framework": ":green-badge[Application generation]",
    "e2a-managed-providers": ":violet-badge[Managed bindings]",
    "capability-oriented-dsa": ":gray-badge[Algorithms]",
}

SKILLS = (
    ("Finance domain", "Check ledger integrity, review adjustments, distinguish duplicates from revisions, and explain payment variances.",
     [("Settlement skills", "financial-settlement-platform/tree/main/skills"),
      ("Reconciliation skills", "payment-reconciliation-engine/tree/main/skills")]),
    ("Core architecture", "Governed agents, replay-safe execution, base-class contracts, configuration, ports and abstraction boundaries.",
     [("E2A skills", "e2a-framework/tree/main/skills"), ("A2C skills", "a2c-framework/tree/main/skills")]),
    ("Platform architecture", "Enterprise-to-cloud mapping, non-functional requirements, release gates and evidence.",
     [("E2A skills", "e2a-framework/tree/main/skills")]),
)

header(
    "Docs, repos and skills", "explore",
    intro="Explore the framework contracts, applications and evidence behind the Showcase.",
)

studio, replay, portfolio = st.columns(3)
with studio, st.container(border=True):
    st.markdown(":blue-badge[Framework guide]")
    st.markdown("**Agent Framework Studio**")
    st.write("Compare execution patterns, inspect contracts and follow a generated scaffold.")
    st.link_button("Open Agent Framework Studio", "/framework-studio", type="primary")
with replay, st.container(border=True):
    st.markdown(":orange-badge[Recorded replay]")
    st.markdown("**Finance GenAI Assistant**")
    st.write("Follow evidence gathering, approval and ledger confirmation in the finance example.")
    st.link_button("Open Finance Assistant replay", "/finance-assistant?tab=adaptive")
with portfolio, st.container(border=True):
    st.markdown(":violet-badge[Architecture and evidence]")
    st.markdown("**Engineering portfolio**")
    st.write("Browse the architectural decisions and verification evidence behind the projects.")
    st.link_button("Open the engineering portfolio", "https://subhamviky.github.io/subhamviky/")

st.subheader("Framework documentation")
st.write("Quickstarts, guides and the API reference for the whole framework family. The cards below open the design documents.")
st.link_button("Open the E2A Framework Documentation", DOCS_URL, type="primary")
for start in range(0, len(FRAMEWORKS), 2):
    for column, framework in zip(st.columns(2), FRAMEWORKS[start:start + 2]):
        with column, st.container(border=True):
            name = framework["name"]
            st.markdown(FRAMEWORK_BADGES[name])
            st.markdown(f"**{name}**")
            st.write(framework["what"])
            label, path = framework["docs"][0]
            st.link_button(label, f"{GH}/{path}")
            st.markdown(f"[Repository]({GH}/{name})")
            if framework["docs"][1:]:
                with st.expander("More architecture documents"):
                    for label, path in framework["docs"][1:]:
                        st.markdown(f"- [{label}]({GH}/{path})")

st.subheader("Service repositories")
for start in range(0, len(PROJECTS), 2):
    for column, project in zip(st.columns(2), PROJECTS[start:start + 2]):
        with column, st.container(border=True):
            st.markdown(f":green-badge[{project['role']}]")
            st.markdown(f"**{project['name']}**")
            st.write(project["what"])
            st.link_button("Open repository", f"{GH}/{project['name']}")

st.subheader("Agent skills by audience")
st.caption("Fourteen advisory, read-only skills in the open SKILL.md format.")
for who, what, links in SKILLS:
    with st.expander(who):
        st.write(what)
        for label, path in links:
            st.markdown(f"- [{label}]({GH}/{path})")
st.info(
    "The first activation check used one host and model, with two runs per prompt. "
    "It loaded the intended skill for all 14 positive prompts. It missed one adversarial prompt, "
    "where the assistant refused safely without the skill. The advice itself remains unvalidated.",
    icon=":material/info:",
)

with st.expander("Run the Showcase locally"):
    st.code("pip install -r requirements.txt\nstreamlit run app.py", language="bash")
    st.caption("Requires Python 3.10 or newer and Streamlit. The replay runs locally without an account or database.")
