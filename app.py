import streamlit as st

from showcase.ui import sidebar_help

st.set_page_config(page_title="Enterprise Agentic Showcase", page_icon=":material/account_balance:", layout="wide")
pages = [
    st.Page("showcase/views/overview.py", title="Overview", icon=":material/home:", default=True),
    st.Page("showcase/views/workflows.py", title="Financial workflows", icon=":material/payments:"),
    st.Page("showcase/views/agentic.py", title="Agentic AI scenarios", icon=":material/smart_toy:"),
    st.Page("showcase/views/live.py", title="Try it live (local)", icon=":material/play_circle:"),
    st.Page("showcase/views/governance.py", title="Governance and reliability", icon=":material/verified_user:"),
    st.Page("showcase/views/frameworks.py", title="Frameworks and docs", icon=":material/menu_book:"),
]
sidebar_help()
st.navigation(pages).run()
