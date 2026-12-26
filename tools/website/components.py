"""The parts pages are made of. A page places one with {{ name }} or {{ name: argument }} on its own line.

Each function returns HTML without blank lines (Markdown would end the HTML block there). Text comes from
showcase/content.py and data/, so a fact is written once. Styles are in web/assets/css/showcase.css.
"""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

from showcase import browser_api, content, matching
from tools.website import assistant, builders, docs_page, evidence, guide, pages, patterns, providers_page, studio
from tools.website.parts import ROOT, bullets, card, cards, figure, flow, inline, load, page_link, table
from tools.website.related import RELATED, continue_from_here, trail

RECORDINGS = ROOT / "data" / "recordings"
BADGES = {
    "explore": "Explore · static",
    "replay": "Replay · recorded output",
    "live": "Live · local",
    "browser": "Runs in your browser",
}


def scenario() -> tuple[dict, dict]:
    return load(RECORDINGS / "cloud_scenario.json"), load(ROOT / "data" / "website" / "cloud_scenario_steps.json")


# ---------------------------------------------------------------------------- every page
def badge(arg: str) -> str:
    """{{ badge: replay cloud_scenario }}: what kind of evidence the page shows, and the recording's origin."""
    mode, _, source = arg.partition(" ")
    line = f'<span class="sc-badge sc-b-{mode}">{BADGES[mode]}</span>'
    if source:
        rec = load(RECORDINGS / f"{source}.json")
        line += f' <span class="sc-origin">recorded {rec["recorded_at"]} · {escape(rec["source"])}</span>'
    return f'<p class="sc-evidence">{line}</p>'


def page_end(arg: str) -> str:
    """Added to every page: where to continue, the glossary and the data statement."""
    terms = "".join(f"<dt>{escape(t)}</dt><dd>{escape(d)}</dd>" for t, d in content.GLOSSARY.items())
    return ((continue_from_here(arg) if arg in RELATED else "")
            + '<aside class="sc-end"><details><summary>Plain-English glossary</summary>'
            f"<dl>{terms}</dl></details>"
            "<p>All data is synthetic. Nothing here writes to a database or calls a cloud service.</p></aside>")


# ---------------------------------------------------------------------------- overview
def hero(arg: str) -> str:
    recording, _ = scenario()
    profiles = len(list((ROOT / "data" / "providers").glob("*.yaml")))
    facts = [(len(content.PROJECTS), "finance services"), (len(recording["steps"]), "recorded steps on Google Cloud"),
             (profiles, "provider profiles"), (len(content.ROLE_PATHS), "reading paths by role")]
    items = "".join(f"<li><strong>{n}</strong> {escape(t)}</li>" for n, t in facts)
    return ('<div class="sc-hero"><h1>Enterprise Agentic Showcase</h1>'
            '<p class="sc-lead">Money must move once and balance. This shows what it takes to keep that true when an '
            "AI assistant joins the work.</p>"
            '<div class="sc-actions"><button type="button" class="sc-search">Search the showcase</button>'
            '<a href="#start-here">Choose your path</a></div>'
            f'<ul class="sc-facts">{items}</ul></div>')


def positioning(arg: str) -> str:
    return ('<div class="sc-about"><p><strong>Subham Gupta</strong> · 13+ years of enterprise platform engineering on '
            "a charges and settlement platform.</p>"
            f"<p><strong>Professional Agentic AI work:</strong> {escape(content.PROFESSIONAL_AGENTIC_AI_WORK)}</p>"
            f"<p><strong>Positioning:</strong> {escape(content.POSITIONING)}</p>"
            '<p class="sc-small">This showcase is separate from that professional work: independent engineering with '
            "synthetic data, not a production AI deployment. "
            f'<a href="{content.DOCS_URL}">E2A Framework Docs</a> · '
            f'<a href="{content.PORTFOLIO_URL}">Engineering portfolio</a></p></div>')


def role_paths(arg: str) -> str:
    out = []
    for path in content.ROLE_PATHS:
        more = "".join(f"<li>{page_link(t, label)}</li>" for t, label in [path["also"], *path.get("more", [])])
        out.append(f'<article class="sc-card"><div><h3>{escape(path["role"])}</h3><p>{inline(path["why"])}</p></div>'
                   f'<div><p>{page_link(path["page"], path["label"], "sc-primary")}</p>'
                   f"<ul>{more}</ul></div></article>")
    return f'<div class="sc-cards sc-paths">{"".join(out)}</div>'


def services(arg: str) -> str:
    return cards(
        card(p["name"], f'<p>{escape(p["what"])}</p><ul class="sc-chips">{"".join(f"<li>{escape(i)}</li>" for i in p["shows"])}</ul>',
             p["role"], f'<a href="{content.GH}/{p["name"]}">Source on GitHub</a>') for p in content.PROJECTS)


def evidence_kinds(arg: str) -> str:
    return table(["Content", "What it is", "What it is not"], content.EVIDENCE_KINDS)


def journey(arg: str) -> str:
    return table(["Stage", "Principle", "Where it is exercised", "Status here"], content.JOURNEY)


ABOUT = {
    "payments-reconciliation": ": follow one order to a closed exception",
    "finance-assistant": ": what it does and refuses",
    "guardrails": ": why it can be trusted",
    "managed-providers": ": offerings per kind of AI call, and the models × clouds matrix",
    "reading-guide": ": paths by role and by time, and every design document",
    "evidence": ": what ran, what it showed and what it does not show",
    "ai-assisted-sdlc": ": how the finance services were built and are changed",
    "capability-algorithms": ": business questions answered live",
}


def page_index(arg: str) -> str:
    """Every page by menu group, for readers who want the whole list."""
    out = []
    for group in pages.GROUPS:
        items = "".join(f'<li><a href="{pages.link(p.slug)}">{escape(p.title)}</a>{ABOUT.get(p.slug, "")}</li>' for p in pages.PAGES
                        if p.group == group and p.slug)
        out.append(f"<section><h3>{group}</h3><ul>{items}</ul></section>")
    return f'<div class="sc-index">{"".join(out)}</div>'


# ---------------------------------------------------------------------------- diagrams
# Positions are box centres. "wide" is for desktop, "tall" for phones, so text stays readable on both.
ARCHITECTURE = {
    "name": "architecture",
    "title": "How the services and the finance assistant connect",
    "nodes": {
        "o2c": ("Order to cash", "orders, restock agent", ""),
        "settlement": ("Settlement", "ledger, outbox", ""),
        "audit": ("Audit", "risk findings", ""),
        "recon": ("Reconciliation", "matching, exceptions", ""),
        "assistant": ("Finance assistant", "reads, proposes", "sc-agent"),
        "person": ("Finance approver", "a second person", "sc-person"),
    },
    "wide": (800, 390, {"o2c": (105, 60), "settlement": (400, 60), "audit": (695, 60), "recon": (695, 195),
                        "assistant": (400, 330), "person": (105, 330)}),
    "tall": (370, 640, {"o2c": (95, 50), "settlement": (95, 190), "audit": (275, 50), "recon": (275, 330),
                        "assistant": (95, 460), "person": (95, 590)}),
    # from, to, label, dashed, {layout: (path, label x, label y)}
    "edges": [
        ("payment", False, {"wide": ("M195 60H305", 250, 50), "tall": ("M95 80V156", 54, 124)}),
        ("settlement event", False, {"wide": ("M490 60H600", 546, 50), "tall": ("M150 160L230 84", 266, 126)}),
        ("settlements", False, {"wide": ("M470 90L608 160", 575, 122), "tall": ("M160 220L236 296", 246, 246)}),
        ("one posting", False, {"wide": ("M375 300V94", 326, 200), "tall": ("M65 430V224", 116, 332)}),
        ("reads all three", True, {"wide": ("M440 300L614 216", 566, 276), "tall": ("M135 430L226 364", 252, 412)}),
        ("proposal", False, {"wide": ("M310 318H199", 254, 308), "tall": ("M75 490V556", 38, 528)}),
        ("approval", False, {"wide": ("M195 344H306", 254, 366), "tall": ("M115 560V494", 156, 528)}),
    ],
}


def architecture(arg: str) -> str:
    return figure(ARCHITECTURE, "Solid arrows move data or money. Dashed arrows are read-only. The assistant has a single "
                  "write path, and it passes through a second person.")


def money_flow(arg: str) -> str:
    stages = ["Order paid", "Settlement completed", "Audit finding", "Bank statement matched", "Exception", "Proposal",
              "Approved write-off", "Exception resolved"]
    return flow(stages)


# ---------------------------------------------------------------------------- payments and reconciliation
def replay(arg: str) -> str:
    """The recorded run as a list; replay.js turns it into a player. Readable in full without JavaScript."""
    recording, notes = scenario()
    lanes, kinds = notes["lanes"], notes["kinds"]
    names = list(lanes)
    items = []
    for step in recording["steps"]:
        n = notes["steps"][step["step"]]
        start, end = names.index(n["from"]), names.index(n["to"])
        who = lanes[n["from"]] if start == end else f'{lanes[n["from"]]} → {lanes[n["to"]]}'
        items.append(
            f'<li class="sc-step" id="step-{step["step"]}" data-step="{step["step"]}" data-from="{start}" data-to="{end}" '
            f'data-kind="{n["kind"]}"><p class="sc-step-head"><span class="sc-num">Step {step["step"]}</span> '
            f'<span class="sc-kind sc-k-{n["kind"]}">{escape(kinds[n["kind"]])}</span> <span class="sc-pass">Passed</span></p>'
            f'<h3>{escape(step["title"])}</h3><p class="sc-who">{escape(who)}</p>'
            f'<pre class="sc-out"><code>{escape(step["detail"])}</code></pre></li>')
    heads = "".join(f"<span>{escape(v)}</span>" for v in lanes.values())
    return (f'<div class="sc-replay" data-lanes="{len(lanes)}"><div class="sc-lanes" aria-hidden="true">'
            f'<div class="sc-lane-heads">{heads}</div><div class="sc-lane-rows"></div></div>'
            f'<ol class="sc-steps">{"".join(items)}</ol></div>'
            f'<p class="sc-small">Correlation id of the run: <code>{escape(recording["correlation_id"])}</code>. A '
            "correlation id lets one request be followed through every service's logs. Step text and results are the "
            "recording, unchanged. Who takes part and the coloured labels were added for this page.</p>")


def reconcile(arg: str) -> str:
    """The statement table with its results already worked out; reconcile.js makes it editable."""
    rows = [dict(zip(matching.COLUMNS, r)) for r in matching.SAMPLE]
    result = browser_api.reconcile(rows, content.WRITE_OFF_LIMIT)
    heads = ["Bank line", "Bank amount", "Settlement", "Settlement amount"]
    body = "".join(
        "<tr>" + "".join(f'<td data-label="{h}"><input aria-label="{h}, row {i}" data-col="{c}" value="{escape(r[c])}"></td>'
                         for h, c in zip(heads, matching.COLUMNS))
        + f'<td data-label="Difference" class="sc-diff">{escape(r["difference"] or "")}</td>'
        + f'<td data-label="Outcome" class="sc-outcome">{escape(r["outcome"])}</td></tr>'
        for i, r in enumerate(result["rows"], 1))
    counts = " · ".join(f"{k}: {v}" for k, v in result["counts"].items())
    sample = escape(json.dumps(matching.sample_csv()))
    return (f'<div class="sc-tool" id="reconcile" data-sample="{sample}" data-max="{matching.MAX_ROWS}">'
            '<div class="sc-controls"><label>Write-off limit (EUR) '
            f'<input id="rc-limit" inputmode="decimal" value="{content.WRITE_OFF_LIMIT}"></label>'
            '<label class="sc-file">Upload a CSV <input id="rc-file" type="file" accept=".csv,text/csv"></label>'
            '<button type="button" id="rc-sample">Download a sample CSV</button></div>'
            f'<table class="sc-table sc-edit"><thead><tr>{"".join(f"<th scope=col>{h}</th>" for h in heads)}'
            "<th scope=col>Difference</th><th scope=col>Outcome</th></tr></thead>"
            f"<tbody>{body}</tbody></table>"
            '<div class="sc-controls"><button type="button" id="rc-add">Add a row</button>'
            '<button type="button" id="rc-reset">Reset</button></div>'
            f'<p class="sc-small">CSV columns: {", ".join(matching.COLUMNS)}. Up to {matching.MAX_ROWS} rows. To leave a '
            "row out, clear its bank line and bank amount.</p>"
            f'<p id="rc-counts"><strong>{escape(counts)}</strong></p>'
            '<p id="rc-status" class="sc-small" role="status">Change any value and the page works out the new outcomes. '
            "The first change downloads a Python runtime (about 6 MB compressed) and takes a few seconds.</p></div>")


# ---------------------------------------------------------------------------- tabs written in a page's own text
def tabs(arg: str) -> str:
    """{{ tabs: view Explore the Studio }}, then {{ tab: tour Tour }} text {{ endtab }} for each, then {{ endtabs }}."""
    param, _, label = arg.partition(" ")
    return f'<div class="sc-choices" data-param="{param}" data-style="tabs" data-label="{escape(label)}" markdown="1">'


def tab(arg: str) -> str:
    key, _, label = arg.partition(" ")
    return f'<section class="sc-panel" id="tab-{key}" data-id="{key}" data-label="{escape(label)}" markdown="1">'


def endtab(arg: str) -> str:
    return "</section>"


def endtabs(arg: str) -> str:
    return "</div>"


LAYOUT = ("tabs", "tab", "endtab", "endtabs")
COMPONENTS = {f.__name__: f for f in (
    badge, trail, page_end, hero, positioning, role_paths, services, evidence_kinds, journey, page_index, architecture,
    money_flow, replay, reconcile, tabs, tab, endtab, endtabs)}
for module in (docs_page, assistant, builders, evidence, guide, patterns, providers_page, studio):
    COMPONENTS |= module.COMPONENTS
