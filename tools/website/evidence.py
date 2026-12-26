"""Results, recordings and the AI-assisted build record. The facts and their sources are in data/website/evidence.json."""
import re
from html import escape

from showcase.content import GH
from tools.website.levels import level
from tools.website.pages import link
from tools.website.parts import ROOT, card, cards, inline, load, table


def evidence() -> dict:
    return load(ROOT / "data" / "website" / "evidence.json")


def source_link(name: str) -> str:
    s = evidence()["sources"][name]
    return f'<a href="https://github.com/{s["repo"]}/blob/{s["commit"]}/{s["path"]}">{escape(s["label"])}</a>'


def results(arg: str) -> str:
    out = []
    for r in evidence()["results"]:
        text = re.sub(r"\]\(page:([\w-]+)\)", lambda m: f"]({link(m[1])})", r["result"])
        out.append(card(r["title"], f'<p>{level(r["level"], r["with"])}</p><p>{inline(r["ran"])}</p><p><strong>Result.</strong> {inline(text)}</p>'
                        f'<p><strong>Limits.</strong> {inline(r["limits"])}</p>', f'{r["kind"]} · {r["date"]}',
                        source_link(r["source"]) if r["source"] else ""))
    return cards(out)


RECORDINGS = (
    ("cloud_scenario", "steps", "payments-reconciliation", "", "Payments and reconciliation"),
    ("assistant_standins", "items", "finance-assistant", "", "Finance AI assistant, Guardrails and controls"),
    ("adaptive_conversation", "turns", "finance-assistant", "tab=adaptive", "Finance AI assistant: Adaptive conversation"),
    ("engineering_aidlc", "steps", "finance-assistant", "tab=engineering", "Finance AI assistant: Engineering AI-DLC"),
)


def recordings(arg: str) -> str:
    rows = []
    for name, part, slug, query, label in RECORDINGS:
        rec = load(ROOT / "data" / "recordings" / f"{name}.json")
        origin = rec.get("source") or f'{rec["mode"]}, code at commit {(rec.get("assistant_commit") or rec["a2c_commit"])[:7]}'
        rows.append([f'<a href="{link(slug, query)}">{escape(label)}</a>', str(len(rec[part])), escape(origin),
                     escape(rec.get("recorded_at", "Not stored in the file")),
                     f'<a href="{GH}/enterprise-agentic-showcase/blob/main/data/recordings/{name}.json" '
                     f'style="white-space:nowrap" aria-label="{name}.json">JSON</a>'])
    return table(["Shown on", "Entries", "Where it comes from", "Recorded", "File"], rows, markup=True)


def built_services(arg: str) -> str:
    rows = []
    for s in evidence()["services"]:
        names = "<br>".join(f"<code>{escape(n)}</code>" for n in s["service"].split(", "))
        scaffold = "<br>".join(f'<a href="{GH}/{s["repo"]}/tree/{b}">{escape(b)}</a>' for b in s["branches"])
        rows.append([f'{names}<br><a href="{GH}/{s["repo"]}">{escape(s["repo"])}</a>', scaffold, inline(s["changed"])])
    return table(["Service", "Untouched scaffold", "What building it changed in A2C"], rows, markup=True)


STAGES = (
    ("G2C", "Generate the class", "Turns the request into a domain class that inherits E2A's controls."),
    ("P0", "Scaffold the project", "Creates the repository: layout, build files, container, configuration."),
    ("A2C", "Add what it needs to run", "Terraform, CI/CD and code for the non-functional requirements, scored before it is written."),
    ("E2A", "Verify", "Static checks on the result. A failure is undone instead of being left half-finished."),
)


def aidlc_stages(arg: str) -> str:
    return cards((card(f"{name}: {title}", f"<p>{escape(what)}</p>") for name, title, what in STAGES), "two")


def source(arg: str) -> str:
    """{{ source: a2c aidlc }}: the documents a section's facts come from, at the commit they were checked."""
    return f'<p class="sc-small">Source: {" · ".join(source_link(n) for n in arg.split())}</p>'


COMPONENTS = {f.__name__: f for f in (results, recordings, built_services, aidlc_stages, source)}
