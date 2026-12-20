import sys

import streamlit as st

# Streamlit Cloud pulls new code into a running process without restarting it, and Python would keep serving the
# old copy of our own modules. Dropping them here makes every rerun import the files that are on disk now.
for _name in [n for n in sys.modules if n == "showcase" or n.startswith("showcase.")]:
    del sys.modules[_name]

from showcase.ui import sidebar_help  # noqa: E402

st.set_page_config(page_title="Enterprise Agentic Showcase", page_icon=":material/account_balance:", layout="wide")
pages = [
    st.Page("showcase/views/overview.py", title="Overview", icon=":material/home:", default=True),
    st.Page(
        "showcase/views/developer_studio.py",
        title="E2A & A2C Developer Studio",
        icon=":material/architecture:",
        url_path="developer-studio",
    ),
    st.Page("showcase/views/workflows.py", title="Financial workflows", icon=":material/payments:"),
    st.Page("showcase/views/concrete_agents.py", title="Concrete agent engineering", icon=":material/hub:", url_path="concrete-agents"),
    st.Page(
        "showcase/views/agentic.py",
        title="Agentic AI scenarios",
        icon=":material/smart_toy:",
        url_path="agentic-ai-scenarios",
    ),
    st.Page("showcase/views/live.py", title="Try it live (local)", icon=":material/play_circle:"),
    st.Page("showcase/views/governance.py", title="Governance and reliability", icon=":material/verified_user:"),
    st.Page("showcase/views/frameworks.py", title="Frameworks and docs", icon=":material/menu_book:"),
]
sidebar_help()
st.navigation(pages).run()
