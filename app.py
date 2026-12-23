import sys

import streamlit as st

# Streamlit Cloud pulls new code into a running process without restarting it, and Python would keep serving the
# old copy of our own modules. Dropping them here makes every rerun import the files that are on disk now.
for _name in [n for n in sys.modules if n == "showcase" or n.startswith("showcase.")]:
    del sys.modules[_name]

from showcase.ui import sidebar_help  # noqa: E402

st.set_page_config(page_title="Enterprise Agentic Showcase", page_icon=":material/account_balance:", layout="wide")
overview = st.Page("showcase/views/overview.py", title="Overview", icon=":material/home:", default=True)
studio = st.Page("showcase/views/developer_studio.py", title="Agent Framework Studio",
                 icon=":material/architecture:", url_path="framework-studio")
builder = st.Page("showcase/views/request_builder.py", title="Request builder", icon=":material/edit_note:",
                  url_path="request-builder")
config_builder = st.Page("showcase/views/config_builder.py", title="Configuration builder", icon=":material/tune:",
                         url_path="config-builder")
api_builder = st.Page("showcase/views/api_builder.py", title="API request builder", icon=":material/api:",
                      url_path="api-builder")
payments = st.Page("showcase/views/workflows.py", title="Payments and reconciliation", icon=":material/payments:",
                   url_path="payments-reconciliation")
patterns = st.Page("showcase/views/concrete_agents.py", title="Agent patterns: MCP, RAG, A2A", icon=":material/hub:",
                   url_path="agent-patterns")
assistant = st.Page("showcase/views/agentic.py", title="Finance AI assistant", icon=":material/smart_toy:",
                    url_path="finance-assistant")
guardrails = st.Page("showcase/views/governance.py", title="Guardrails and controls", icon=":material/verified_user:",
                     url_path="guardrails")
docs = st.Page("showcase/views/frameworks.py", title="Docs, repos and skills", icon=":material/menu_book:",
               url_path="docs")
local = st.Page("showcase/views/live.py", title="Run it locally", icon=":material/play_circle:", url_path="run-locally")
providers = st.Page("showcase/views/managed_providers.py", title="Managed AI providers", icon=":material/cloud:",
                    url_path="managed-providers")
algorithms = st.Page("showcase/views/algorithms.py", title="Capability-oriented algorithms",
                     icon=":material/account_tree:", url_path="capability-algorithms")

# Links shared before the pages were renamed (22 Dec 2026) still open the same page, with their ?tab= or ?view=.
OLD_PATHS = {"developer-studio": studio, "workflows": payments, "concrete-agents": patterns,
             "agentic-ai-scenarios": assistant, "governance": guardrails, "frameworks": docs, "live": local}


def _redirect(old: str, target):
    def go() -> None:
        st.switch_page(target, query_params=dict(st.query_params))
    go.__name__ = f"redirect_{old.replace('-', '_')}"
    return st.Page(go, title=target.title, url_path=old, visibility="hidden")


# The sidebar in four sections: where to start, the finance applications, the platforms underneath them, and
# the builders that compose real requests. The hidden redirects sit in "Start" and never show.
pages = {
    "Start": [overview, docs, local, *[_redirect(old, target) for old, target in OLD_PATHS.items()]],
    "Applications": [payments, assistant, patterns, guardrails],
    "Platforms": [studio, providers, algorithms],
    "Builders": [builder, config_builder, api_builder],
}
sidebar_help()
st.navigation(pages, expanded=True).run()
