"""The reading guide. Its paths and document table are read from docs/PORTFOLIO_ARCHITECTURE_AND_NAVIGATION.md, so the
guide on GitHub and the page here cannot say different things."""
import re
from html import escape

from tools.website.pages import BY_SLUG, link
from tools.website.parts import ROOT, bullets, card, cards, choices, inline, table

GUIDE = ROOT / "docs" / "PORTFOLIO_ARCHITECTURE_AND_NAVIGATION.md"
SHOWCASE = re.compile(r"https://subhamviky\.github\.io/enterprise-agentic-showcase/([\w-]*)/?(?:\?([^)#\s]+))?")


def section(heading: str) -> str:
    """The text under a heading of the guide, with links to the showcase turned into links to this website's pages."""
    text = GUIDE.read_text(encoding="utf-8").partition(f"\n## {heading}\n")[2]
    if not text:
        raise KeyError(heading)
    return re.split(r"\n## ", text)[0].replace("](../README.md)", f"]({link('')})")


def rows(text: str) -> list[list[str]]:
    lines = [line.strip().strip("|") for line in text.splitlines() if line.startswith("|")]
    return [[c.strip() for c in line.split(" | ")] for line in lines if not re.fullmatch(r"[\s|:-]+", line)]


def html(text: str) -> str:
    """Markdown to HTML, with links to the showcase pointing at this website's own pages."""
    def here(match) -> str:
        slug = match[1]
        page = next((p.slug for p in BY_SLUG.values() if slug == p.slug or slug in p.old), None)
        if page is None:
            raise KeyError(f"The guide links to an unknown page: {slug}")
        return link(page, match[2] or "")
    return inline(SHOWCASE.sub(here, text))


def steps(path: str) -> str:
    """A path of the guide as numbered steps. Two steps that open the same page here count once."""
    items, seen = [], set()
    for step in path.split(" → "):
        item, target = html(step[:1].upper() + step[1:] if step[0] != "[" else "[" + step[1].upper() + step[2:]), ""
        if found := re.search(r'href="([^"]+)"', item):
            target = found[1]
        if not target or target not in seen:
            items.append(f"<li>{item}</li>")
        seen.add(target)
    return re.sub(r"\((\d+) min\)", r"(\1&nbsp;min)", f'<ol class="sc-path">{"".join(items)}</ol>')


def role_reading(arg: str) -> str:
    """Three roles. The guide's row on charges, settlement and payment platforms belongs to the platform architect."""
    path = {r[0]: r[1] for r in rows(section("Start here: choose a reading path"))}
    solutions, deployed, platform, payments = list(path)[1:5]
    return choices("role", "tabs", "Target role", [
        ("solutions-architect", solutions, f"<h3>{escape(solutions)}</h3>{steps(path[solutions])}"),
        ("deployed-engineer", deployed, f"<h3>{escape(deployed)}</h3>{steps(path[deployed])}"),
        ("platform-architect", platform, f"<h3>{escape(platform)}</h3>{steps(path[platform])}"
                                         f"<h4>{escape(payments)}</h4>{steps(path[payments])}")])


def time_reading(arg: str) -> str:
    found = rows(section("Start here: choose a reading path"))
    start = next(i for i, r in enumerate(found) if r[0] == "Reader") + 1
    return cards(card(reader, steps(path)) for reader, path in found[start:])


def time_paths(arg: str) -> str:
    """The overview's first choice: how much time the reader has. The first three rows of the same table."""
    found = rows(section("Start here: choose a reading path"))
    start = next(i for i, r in enumerate(found) if r[0] == "Reader") + 1
    out = []
    for reader, path in found[start:start + 3]:
        who, _, time = reader.rstrip(")").partition(" (")
        first = re.search(r'href="([^"]+)"', steps(path))[1]
        out.append(f'<article class="sc-card"><h3>{escape(time[:1].upper() + time[1:])}</h3><p class="sc-small">{escape(who)}</p>'
                   f'{steps(path)}<p class="sc-go"><a class="sc-primary" href="{first}" aria-label="Start: {escape(time)}">Start</a></p></article>')
    return f'<div class="sc-cards sc-three">{"".join(out)}</div>'


def documents(arg: str) -> str:
    head, *body = rows(section("Source-of-truth documentation"))
    return table(head, [[f"<strong>{html(r[0])}</strong>", *map(html, r[1:])] for r in body], markup=True)


def proven(arg: str) -> str:
    text = section("Recent capability integration — what is actually proven").strip()
    return bullets(html(b.replace("\n", " ")) for b in re.split(r"(?:^|\n)- ", text)[1:])


LAYERS = (
    ("Finance GenAI Assistant", "Turns a question into evidence, reasoning and a proposal. A change waits for a second person.", ()),
    ("Finance services", "Own the business rules, the records and who may do what.",
     ("Order to cash", "Reconciliation", "Settlement ledger", "AI audit")),
    ("E2A runtime contracts", "Reusable controls that every service and agent runs through.",
     ("Governance", "Identity", "State", "Idempotency", "Typed tools", "Workflows", "Observability")),
    ("Optional extensions", "Added only where a service needs them.",
     ("Adaptive reads", "Specialist agents", "MCP gateway", "Managed model providers")),
    ("A2C, at build time", "Generates the structure, contracts, infrastructure and release gate. It does not run in the services.", ()),
)


def layers(arg: str) -> str:
    out = "".join(f"<li><strong>{escape(name)}</strong><p>{escape(what)}</p>"
                  + (f'<ul class="sc-chips">{"".join(f"<li>{escape(p)}</li>" for p in parts)}</ul>' if parts else "")
                  + "</li>" for name, what, parts in LAYERS)
    return f'<ol class="sc-layers">{out}</ol>'


COMPONENTS = {f.__name__: f for f in (role_reading, time_reading, time_paths, documents, proven, layers)}
