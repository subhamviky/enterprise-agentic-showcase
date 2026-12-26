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
from tools.website import pages

ROOT = Path(__file__).resolve().parents[2]
RECORDINGS = ROOT / "data" / "recordings"
BADGES = {
    "explore": "Explore · static",
    "replay": "Replay · recorded output",
    "live": "Live · local",
    "browser": "Runs in your browser",
}


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def scenario() -> tuple[dict, dict]:
    return _json(RECORDINGS / "cloud_scenario.json"), _json(ROOT / "data" / "website" / "cloud_scenario_steps.json")


def inline(text: str) -> str:
    """Bold, code and links from the short Markdown used in content.py."""
    def anchor(match: re.Match) -> str:
        label, target = match.groups()
        if target.startswith("/"):
            slug, _, query = target[1:].partition("?")
            target = pages.link(slug, query)
        return f'<a href="{target}">{label}</a>'
    text = escape(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", anchor, text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", text)


def _page_link(view_path: str, label: str, css: str = "") -> str:
    page = pages.BY_VIEW[Path(view_path).stem]
    note = "" if page.ready else ' <span class="sc-app">current app</span>'
    attr = f' class="{css}"' if css else ""
    return f'<a{attr} href="{pages.link(page.slug)}">{escape(label)}</a>{note}'


def _table(headers, rows) -> str:
    head = "".join(f"<th scope=\"col\">{escape(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f'<td data-label="{escape(h)}">{escape(str(c))}</td>' for h, c in zip(headers, row))
                   + "</tr>" for row in rows)
    return f'<table class="sc-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


# ---------------------------------------------------------------------------- every page
def badge(arg: str) -> str:
    """{{ badge: replay cloud_scenario }}: what kind of evidence the page shows, and the recording's origin."""
    mode, _, source = arg.partition(" ")
    line = f'<span class="sc-badge sc-b-{mode}">{BADGES[mode]}</span>'
    if source:
        rec = _json(RECORDINGS / f"{source}.json")
        line += f' <span class="sc-origin">recorded {rec["recorded_at"]} · {escape(rec["source"])}</span>'
    return f'<p class="sc-evidence">{line}</p>'


def page_end(arg: str) -> str:
    """Added to every page: the glossary and the data statement the app keeps in its sidebar."""
    terms = "".join(f"<dt>{escape(t)}</dt><dd>{escape(d)}</dd>" for t, d in content.GLOSSARY.items())
    return ('<aside class="sc-end"><details><summary>Plain-English glossary</summary>'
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
    cards = []
    for path in content.ROLE_PATHS:
        more = "".join(f"<li>{_page_link(t, label)}</li>" for t, label in [path["also"], *path.get("more", [])])
        cards.append(f'<article class="sc-card"><div><h3>{escape(path["role"])}</h3><p>{inline(path["why"])}</p></div>'
                     f'<div><p>{_page_link(path["page"], path["label"], "sc-primary")}</p>'
                     f"<ul>{more}</ul></div></article>")
    return f'<div class="sc-cards sc-paths">{"".join(cards)}</div>'


def services(arg: str) -> str:
    cards = "".join(
        f'<article class="sc-card"><h3>{escape(p["name"])}</h3><p class="sc-small">{escape(p["role"])}</p>'
        f'<p>{escape(p["what"])}</p><ul class="sc-chips">{"".join(f"<li>{escape(s)}</li>" for s in p["shows"])}</ul>'
        f'<p class="sc-go"><a href="{content.GH}/{p["name"]}">Source on GitHub</a></p></article>'
        for p in content.PROJECTS)
    return f'<div class="sc-cards sc-two">{cards}</div>'


def evidence_kinds(arg: str) -> str:
    return _table(["Content", "What it is", "What it is not"], content.EVIDENCE_KINDS)


def journey(arg: str) -> str:
    return _table(["Stage", "Principle", "Where it is exercised", "Status here"], content.JOURNEY)


def page_index(arg: str) -> str:
    """Every page by menu group, for readers who want the whole list."""
    out = []
    for group in pages.GROUPS:
        items = "".join(f"<li>{_page_link(p.view, p.title)}</li>" for p in pages.PAGES
                        if p.group == group and p.slug)
        out.append(f"<section><h3>{group}</h3><ul>{items}</ul></section>")
    return f'<div class="sc-index">{"".join(out)}</div>'


# ---------------------------------------------------------------------------- diagrams
# Positions are box centres. "wide" is for desktop, "tall" for phones, so text stays readable on both.
ARCHITECTURE = {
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


def _svg(spec: dict, layout: str) -> str:
    width, height, places = spec[layout]
    marker = f"arrow-{layout}"
    out = [f'<svg class="sc-{layout}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(spec["title"])}">',
           f'<defs><marker id="{marker}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" '
           'orient="auto-start-reverse"><path d="M0 0L8 4L0 8z"/></marker></defs>']
    for label, dashed, shapes in spec["edges"]:
        path, x, y = shapes[layout]
        css = "sc-edge sc-dashed" if dashed else "sc-edge"
        out.append(f'<path class="{css}" d="{path}" marker-end="url(#{marker})"/>')
        out.append(f'<text class="sc-label" x="{x}" y="{y}">{escape(label)}</text>')
    for name, (title, sub, css) in spec["nodes"].items():
        x, y = places[name]
        w, h = (180, 60) if layout == "wide" else (170, 60)
        out.append(f'<g class="sc-node {css}"><rect x="{x - w / 2:g}" y="{y - h / 2:g}" width="{w}" height="{h}" rx="8"/>'
                   f'<text x="{x}" y="{y - 3}">{escape(title)}</text>'
                   f'<text class="sc-sub" x="{x}" y="{y + 16}">{escape(sub)}</text></g>')
    return "".join(out) + "</svg>"


def architecture(arg: str) -> str:
    return (f'<figure class="sc-figure">{_svg(ARCHITECTURE, "wide")}{_svg(ARCHITECTURE, "tall")}'
            "<figcaption>Solid arrows move data or money. The dashed arrow is read-only: the assistant reads "
            "reconciliation, settlement and audit. It has a single write path, and it passes through a second "
            "person.</figcaption></figure>")


def money_flow(arg: str) -> str:
    stages = ["Order paid", "Settlement completed", "Audit finding", "Bank statement matched", "Exception", "Proposal",
              "Approved write-off", "Exception resolved"]
    return f'<ol class="sc-flow">{"".join(f"<li><span>{escape(s)}</span></li>" for s in stages)}</ol>'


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


COMPONENTS = {f.__name__: f for f in (badge, page_end, hero, positioning, role_paths, services, evidence_kinds, journey,
                                      page_index, architecture, money_flow, replay, reconcile)}
