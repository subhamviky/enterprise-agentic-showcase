"""Every page of the website: its group in the menu, its address and its scripts.

To add a page: write web/<slug>.md and add one Page line below. The menu, the links between pages and the
redirects from older addresses all come from this list.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Page:
    slug: str                       # the address: /<slug>/ ("" is the home page). Never change it; add to `old`.
    title: str
    group: str
    view: str                       # the page's file under showcase/views/ in the Streamlit app ("" for a page the app never had)
    old: tuple[str, ...] = ()       # older addresses that forward here
    scripts: tuple[str, ...] = ()   # files in web/assets/js/


GROUPS = ("Start", "Applications", "Platforms", "Builders", "Architecture and Evidence")

PAGES = (
    Page("", "Overview", "Start", "overview"),
    Page("docs", "Docs, repos and skills", "Start", "frameworks", old=("frameworks",)),
    Page("run-locally", "Run it locally", "Start", "live", old=("live",)),
    Page("payments-reconciliation", "Payments and reconciliation", "Applications", "workflows",
         old=("workflows",), scripts=("replay.js", "reconcile.js")),
    Page("finance-assistant", "Finance AI assistant", "Applications", "agentic",
         old=("agentic-ai-scenarios",), scripts=("choices.js",)),
    Page("agent-patterns", "Agent patterns: MCP, RAG, A2A", "Applications", "concrete_agents", old=("concrete-agents",), scripts=("choices.js",)),
    Page("guardrails", "Guardrails and controls", "Applications", "governance", old=("governance",)),
    Page("framework-studio", "Agent Framework Studio", "Platforms", "developer_studio",
         old=("developer-studio",), scripts=("choices.js", "filter.js")),
    Page("managed-providers", "Managed AI providers", "Platforms", "managed_providers",
         scripts=("choices.js",)),
    Page("capability-algorithms", "Capability-oriented algorithms", "Platforms", "algorithms",
         scripts=("choices.js", "tool.js")),
    Page("request-builder", "Request builder", "Builders", "request_builder", scripts=("choices.js", "tool.js")),
    Page("config-builder", "Configuration builder", "Builders", "config_builder", scripts=("tool.js",)),
    Page("api-builder", "API request builder", "Builders", "api_builder", scripts=("tool.js",)),
    Page("reading-guide", "Reading guide", "Architecture and Evidence", "", scripts=("choices.js",)),
    Page("evidence", "Evidence and limitations", "Architecture and Evidence", ""),
    Page("ai-assisted-sdlc", "AI-assisted SDLC and A2C", "Architecture and Evidence", ""),
)

BY_SLUG = {p.slug: p for p in PAGES}
BY_VIEW = {p.view: p for p in PAGES if p.view}


def link(slug: str, query: str = "", base: str = "./") -> str:
    """The address of a page. In web/ every page sits beside the others, so "./" is right on all of them: Zensical
    turns it into the right relative address on the built page, as it does for "./assets/"."""
    slug = BY_SLUG[slug].slug
    query = f"?{query}" if query else ""
    return f"{base}{slug}/{query}" if slug else f"{base}{query}"
