"""Agent patterns: MCP, RAG, A2A."""
from html import escape

from showcase.agent_patterns import BASE, DESIGN, STEPS
from tools.website.parts import bullets, card, cards, choices

ROLES = (
    ("Applied AI architect / specialist solutions architect",
     "Business case and requirements, then the trust boundaries, data contracts and the deterministic approval boundary "
     "between the agent and the system of record.", "Business case and use cases", "#1-business-case-and-motivation"),
    ("Forward deployed engineer / applied AI engineer",
     "Use cases and acceptance criteria, then the evals, threat model, evidence ledger and the recorded live and Cloud "
     "Run runs.", "Use cases and acceptance criteria", "#2-use-cases-and-acceptance-criteria"),
    ("Agentic AI platform architect",
     "Ownership split, implementation map on E2A, decisions and the deployment kit; for charges, settlement and payment "
     "platforms, data contracts, task lifecycle and failures.", "Ownership and implementation map",
     "#4-high-level-design-and-ownership"),
)


def pattern_roles(arg: str) -> str:
    return cards((card(role, f"<p>{why}</p>", go=f'<a href="{DESIGN}{anchor}">{label}</a>')
                  for role, why, label, anchor in ROLES), "three")


def pattern_steps(arg: str) -> str:
    panels = []
    for n, s in enumerate(STEPS, 1):
        body = (f'<h3>{escape(s["title"])}</h3><p>{escape(s["purpose"])}</p>'
                f'<p><strong>Responsibility:</strong> {escape(s["owner"])}</p>'
                f'<p><strong>What happens</strong></p>{bullets(escape(a) for a in s["actions"])}'
                f'<p class="sc-stop"><strong>Failure boundary:</strong> {escape(s["failure"])}</p>'
                f'<p class="sc-key"><strong>Evidence:</strong> {escape(s["evidence"])}</p>'
                f'<p><a href="{BASE}{s["path"]}">Inspect implementation on GitHub</a></p>')
        panels.append((str(n), s["title"], body))
    return choices("step", "steps", "Implementation step", panels)


COMPONENTS = {"pattern_roles": pattern_roles, "pattern_steps": pattern_steps}
