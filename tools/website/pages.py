"""Every page of the website: its group in the menu, its address and whether it has moved here yet.

To add a page: write web/<slug>.md and add one Page line below. The menu, the links between pages and the
redirects from older addresses all come from this list. A page with ready=False still opens in the current
app, so the menu is complete while pages move one at a time.
"""
from dataclasses import dataclass

APP_URL = "https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/"


@dataclass(frozen=True)
class Page:
    slug: str                       # the address: /<slug>/ ("" is the home page). Never change it; add to `old`.
    title: str
    group: str
    view: str                       # the page's file under showcase/views/ in the Streamlit app
    ready: bool = False
    old: tuple[str, ...] = ()       # older addresses that forward here
    scripts: tuple[str, ...] = ()   # files in web/assets/js/


GROUPS = ("Start", "Applications", "Platforms", "Builders")

PAGES = (
    Page("", "Overview", "Start", "overview", ready=True),
    Page("docs", "Docs, repos and skills", "Start", "frameworks", ready=True, old=("frameworks",)),
    Page("run-locally", "Run it locally", "Start", "live", ready=True, old=("live",)),
    Page("payments-reconciliation", "Payments and reconciliation", "Applications", "workflows", ready=True,
         old=("workflows",), scripts=("replay.js", "reconcile.js")),
    Page("finance-assistant", "Finance AI assistant", "Applications", "agentic", ready=True,
         old=("agentic-ai-scenarios",), scripts=("choices.js",)),
    Page("agent-patterns", "Agent patterns: MCP, RAG, A2A", "Applications", "concrete_agents",
         ready=True, old=("concrete-agents",), scripts=("choices.js",)),
    Page("guardrails", "Guardrails and controls", "Applications", "governance", ready=True, old=("governance",)),
    Page("framework-studio", "Agent Framework Studio", "Platforms", "developer_studio", ready=True,
         old=("developer-studio",), scripts=("choices.js", "filter.js")),
    Page("managed-providers", "Managed AI providers", "Platforms", "managed_providers", ready=True,
         scripts=("choices.js",)),
    Page("capability-algorithms", "Capability-oriented algorithms", "Platforms", "algorithms"),
    Page("request-builder", "Request builder", "Builders", "request_builder"),
    Page("config-builder", "Configuration builder", "Builders", "config_builder"),
    Page("api-builder", "API request builder", "Builders", "api_builder"),
)

BY_SLUG = {p.slug: p for p in PAGES}
BY_VIEW = {p.view: p for p in PAGES}


def link(slug: str, query: str = "", base: str = "./") -> str:
    """The address of a page. In web/ every page sits beside the others, so "./" is right on all of them: Zensical
    turns it into the right relative address on the built page, as it does for "./assets/"."""
    page = BY_SLUG[slug]
    query = f"?{query}" if query else ""
    if page.ready:
        return f"{base}{slug}/{query}" if slug else f"{base}{query}"
    return f"{APP_URL}{slug}{query}"
