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
    old: tuple[str, ...] = ()       # older addresses that forward here
    scripts: tuple[str, ...] = ()   # files in web/assets/js/


SITE = "https://subhamviky.github.io/enterprise-agentic-showcase/"
GROUPS = ("Start", "Applications", "Platforms", "Builders", "Architecture and Evidence")

PAGES = (
    Page("", "Overview", "Start"),
    Page("docs", "Docs, repos and skills", "Start", old=("frameworks",)),
    Page("run-locally", "Run it locally", "Start", old=("live",)),
    Page("payments-reconciliation", "Payments and reconciliation", "Applications",
         old=("workflows",), scripts=("replay.js", "reconcile.js")),
    Page("finance-assistant", "Finance AI assistant", "Applications",
         old=("agentic-ai-scenarios",), scripts=("choices.js",)),
    Page("agent-patterns", "Agent patterns: MCP, RAG, A2A", "Applications", old=("concrete-agents",), scripts=("choices.js",)),
    Page("guardrails", "Guardrails and controls", "Applications", old=("governance",)),
    Page("framework-studio", "Agent Framework Studio", "Platforms",
         old=("developer-studio",), scripts=("choices.js", "filter.js")),
    Page("managed-providers", "Managed AI providers", "Platforms",
         scripts=("choices.js",)),
    Page("capability-algorithms", "Capability-oriented algorithms", "Platforms",
         scripts=("choices.js", "tool.js")),
    Page("request-builder", "Request builder", "Builders", scripts=("choices.js", "tool.js")),
    Page("config-builder", "Configuration builder", "Builders", scripts=("tool.js",)),
    Page("api-builder", "API request builder", "Builders", scripts=("tool.js",)),
    Page("reading-guide", "Reading guide", "Architecture and Evidence", scripts=("choices.js",)),
    Page("evidence", "Evidence and limitations", "Architecture and Evidence"),
    Page("ai-assisted-sdlc", "AI-assisted SDLC and A2C", "Architecture and Evidence"),
)

BY_SLUG = {p.slug: p for p in PAGES}


def link(slug: str, query: str = "", base: str = "./") -> str:
    """The address of a page. In web/ every page sits beside the others, so "./" is right on all of them: Zensical
    turns it into the right relative address on the built page, as it does for "./assets/"."""
    slug = BY_SLUG[slug].slug
    query = f"?{query}" if query else ""
    return f"{base}{slug}/{query}" if slug else f"{base}{query}"
