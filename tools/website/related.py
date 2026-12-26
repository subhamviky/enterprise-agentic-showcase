"""How each page connects to the rest: the line under its title and "Continue from here" at its end.

The showcase shows the engineering, E2A Docs explains how the framework works, and the GitHub repositories hold the
code. To change a page's links, change its entry here. An address is written as `showcase:<page>`, `docs:<page>` (E2A
Docs) or `code:<repository>/<path>`. Links always appear in the order of KINDS; a page has three to five.
"""
from html import escape

from showcase.content import DOCS_URL, GH
from tools.website.pages import BY_SLUG, link

KINDS = ("How it works", "API reference", "Implementation", "Example", "Design document")
PLACES = {"docs": "E2A Docs", "code": "GitHub", "showcase": "This website"}
MOST = 5

ASSISTANT = "enterprise-finance-genai-assistant"
FAMILY = ("Design document", "code:e2a-framework/docs/design/system/E2A_FAMILY_SYSTEM_DESIGN.md", "The framework family as one system")

# page: (its repository, [(kind, address, label), ...]). The overview has none: it lists every page.
RELATED = {
    "docs": ("e2a-framework", [
        ("How it works", "docs:architecture", "How the parts of E2A fit"),
        ("API reference", "docs:core/reference", "E2A Core API"),
        ("Example", "showcase:framework-studio", "Agent Framework Studio"),
        ("Example", "showcase:reading-guide", "Reading guide: an order to read them in"),
        FAMILY]),
    "run-locally": (ASSISTANT, [
        ("How it works", "docs:settlement", "One settlement exception, end to end"),
        ("Implementation", f"code:{ASSISTANT}", "The assistant's repository"),
        ("Example", "showcase:finance-assistant", "The same scenarios, recorded"),
        ("Design document", f"code:{ASSISTANT}/docs/design/GENAI_ASSISTANT_DESIGN.md", "Finance assistant design")]),
    "payments-reconciliation": ("payment-reconciliation-engine", [
        ("How it works", "docs:settlement", "One settlement exception, end to end"),
        ("Implementation", "code:payment-reconciliation-engine", "The reconciliation engine"),
        ("Example", "showcase:finance-assistant", "The assistant that explained this exception"),
        ("Design document", "code:financial-settlement-platform/docs/design/SETTLEMENT_PLATFORM_DESIGN.md", "Settlement: ledger, outbox, saga"),
        ("Design document", "code:payment-reconciliation-engine/docs/design/RECONCILIATION_DESIGN.md", "Reconciliation: matching and exceptions")]),
    "finance-assistant": (ASSISTANT, [
        ("How it works", "docs:orchestration", "Adaptive agents: read-only evidence, approved changes"),
        ("API reference", "docs:adaptive-reference", "Adaptive agents API"),
        ("Implementation", f"code:{ASSISTANT}", "The assistant's repository"),
        ("Example", "showcase:guardrails", "Each control and the attempt to break it"),
        ("Design document", f"code:{ASSISTANT}/docs/design/GENAI_ASSISTANT_DESIGN.md", "Finance assistant design")]),
    "agent-patterns": ("e2a-managed-providers", [
        ("How it works", "docs:core/concepts", "The five ideas behind an E2A agent"),
        ("API reference", "docs:core/reference", "E2A Core API"),
        ("Implementation", "code:e2a-managed-providers/examples/concrete_agents", "The concrete agents, with tests"),
        ("Example", "showcase:framework-studio", "Agent Framework Studio: compare the patterns"),
        ("Design document", "code:e2a-managed-providers/docs/design/CONCRETE_AGENTS_DESIGN.md", "Concrete agents design")]),
    "guardrails": ("e2a-framework", [
        ("How it works", "docs:core/concepts", "Reading and changing are different doors"),
        ("API reference", "docs:contracts", "API contracts: what each call guarantees"),
        ("Implementation", "code:e2a-framework", "The framework's repository"),
        ("Example", "showcase:evidence", "Evidence and limitations"),
        ("Design document", "code:e2a-framework/docs/design/core/E2A_FRAMEWORK_DESIGN.md", "E2A core design")]),
    "framework-studio": ("e2a-framework", [
        ("How it works", "docs:architecture", "How the parts of E2A fit"),
        ("API reference", "docs:core/reference", "E2A Core API"),
        ("Implementation", "code:e2a-managed-providers", "Managed provider implementations"),
        ("Example", "showcase:agent-patterns", "Concrete agents, step by step"),
        FAMILY]),
    "managed-providers": ("e2a-managed-providers", [
        ("How it works", "docs:providers", "Choose a provider"),
        ("API reference", "docs:providers/profiles", "Compare the profiles, connection by connection"),
        ("Implementation", "code:e2a-managed-providers", "The provider bindings"),
        ("Example", "showcase:config-builder", "Compose a provider profile"),
        ("Design document", "code:e2a-managed-providers/docs/design/core/E2A_MANAGED_PROVIDERS_CORE_DESIGN.md", "Managed providers core design")]),
    "capability-algorithms": ("capability-oriented-dsa", [
        ("How it works", "code:capability-oriented-dsa/docs/architecture.md", "State, operations and algorithms, kept apart"),
        ("Implementation", "code:capability-oriented-dsa", "The library, with tests"),
        ("Example", "showcase:framework-studio", "Agent Framework Studio: contracts and patterns")]),
    "request-builder": ("a2c-framework", [
        ("How it works", "docs:build/lifecycle", "How a build works"),
        ("API reference", "docs:build/requests", "Every field and every option"),
        ("Implementation", "code:a2c-framework", "The build tools"),
        ("Example", "showcase:ai-assisted-sdlc", "The finance services built this way"),
        ("Design document", "code:a2c-framework/docs/design/a2c/A2C_FRAMEWORK_DESIGN.md", "A2C design")]),
    "config-builder": ("e2a-managed-providers", [
        ("How it works", "docs:providers", "Choose a provider"),
        ("API reference", "docs:providers/profiles", "Compare the profiles, connection by connection"),
        ("Implementation", "code:e2a-managed-providers", "The provider bindings"),
        ("Example", "showcase:managed-providers", "What each provider offers per kind of AI call"),
        ("Design document", "code:e2a-managed-providers/docs/design/matrix/MODEL_CLOUD_MATRIX.md", "Models × clouds matrix")]),
    "api-builder": ("financial-settlement-platform", [
        ("How it works", "docs:settlement", "One settlement exception, end to end"),
        ("Implementation", "code:financial-settlement-platform", "The settlement service"),
        ("Example", "showcase:payments-reconciliation", "These services in one recorded run"),
        ("Design document", "code:financial-settlement-platform/docs/design/SETTLEMENT_PLATFORM_DESIGN.md", "Settlement design"),
        ("Design document", "code:order-to-cash-agentic-ai/docs/design/O2C_DESIGN.md", "Order-to-cash design")]),
    "reading-guide": ("e2a-framework", [
        ("How it works", "docs:architecture", "How the parts of E2A fit"),
        ("API reference", "docs:contracts", "API contracts: what each call guarantees"),
        ("Example", "showcase:framework-studio", "Agent Framework Studio"),
        ("Example", "showcase:evidence", "Evidence and limitations"),
        FAMILY]),
    "evidence": (ASSISTANT, [
        ("How it works", "docs:evidence", "How the framework itself is tested"),
        ("Implementation", f"code:{ASSISTANT}/docs/EVIDENCE.md", "The assistant's evidence record"),
        ("Example", "showcase:guardrails", "Each control and the attempt to break it"),
        ("Design document", "code:e2a-managed-providers/docs/design/CONCRETE_AGENT_EVIDENCE_LEDGER.md", "Concrete agent evidence ledger")]),
    "ai-assisted-sdlc": ("a2c-framework", [
        ("How it works", "docs:build/lifecycle", "How a build works"),
        ("API reference", "docs:build/aidlc-reference", "E2A AI-DLC API"),
        ("Implementation", "code:a2c-framework", "The build tools"),
        ("Example", "showcase:request-builder", "Compose a build request"),
        ("Design document", "code:e2a-framework/docs/design/aidlc/E2A_AIDLC_DESIGN.md", "AI-DLC design")]),
}


def address(target: str) -> tuple[str, str]:
    """(where it is, its address)"""
    place, _, path = target.partition(":")
    if place == "showcase":
        return place, link(BY_SLUG[path].slug)
    if place == "docs":
        return place, f"{DOCS_URL}{path}/"
    repository, _, file = path.partition("/")
    kind = "blob" if file.endswith(".md") else "tree"
    return place, f"{GH}/{repository}" + (f"/{kind}/main/{file}" if file else "")


def trail(slug: str) -> str:
    """The line under the title: this page, the matching page of E2A Docs, and the code."""
    repository, links = RELATED[slug]
    docs = next(((t, label) for _, t, label in links if t.startswith("docs:")), None)
    parts = ['<li aria-current="page"><strong>See it</strong> this page</li>']
    if docs:
        parts.append(f'<li><strong>How it works</strong> <a href="{address(docs[0])[1]}">{escape(docs[1])}</a> (E2A Docs)</li>')
    parts.append(f'<li><strong>The code</strong> <a href="{GH}/{repository}">{repository}</a> (GitHub)</li>')
    return f'<nav class="sc-trail" aria-label="This topic elsewhere"><ul>{"".join(parts)}</ul></nav>'


def continue_from_here(slug: str) -> str:
    items = []
    for kind, target, label in RELATED[slug][1]:
        place, url = address(target)
        items.append(f'<li><span>{kind}</span><a href="{url}">{escape(label)}</a><small>{PLACES[place]}</small></li>')
    return ('<nav class="sc-continue" aria-labelledby="continue-from-here"><h2 id="continue-from-here">Continue from here</h2>'
            f'<ul>{"".join(items)}</ul></nav>')
