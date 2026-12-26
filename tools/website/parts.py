"""Helpers the components share: text, tables, cards, choices and diagrams, each returned as HTML."""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

from tools.website import pages

ROOT = Path(__file__).resolve().parents[2]


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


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


def page_link(view_path: str, label: str, css: str = "") -> str:
    page = pages.BY_VIEW[Path(view_path).stem]
    note = "" if page.ready else ' <span class="sc-app">current app</span>'
    attr = f' class="{css}"' if css else ""
    return f'<a{attr} href="{pages.link(page.slug)}">{escape(label)}</a>{note}'


def table(headers, rows, markup: bool = False) -> str:
    """Rows become labelled blocks on a phone. Cells are plain text, or HTML with markup=True."""
    show = str if markup else lambda cell: escape(str(cell))
    head = "".join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    body = "".join("<tr>" + "".join(f'<td data-label="{escape(h)}">{show(c)}</td>' for h, c in zip(headers, row))
                   + "</tr>" for row in rows)
    return f'<table class="sc-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def bullets(items) -> str:
    return f'<ul>{"".join(f"<li>{i}</li>" for i in items)}</ul>'


def details(summary: str, body: str) -> str:
    return f"<details><summary>{summary}</summary>{body}</details>"


def code(text: str) -> str:
    """A block that wraps long lines. Blank lines are kept without ending the HTML block."""
    body = re.sub(r"\n(?=\n)", "&#10;", escape(text))
    return f'<pre class="sc-out"><code>{body}</code></pre>'


def data(value) -> str:
    return code(json.dumps(value, indent=2, ensure_ascii=False))


def card(title: str, body: str, label: str = "", go: str = "") -> str:
    label = f'<p class="sc-small">{escape(label)}</p>' if label else ""
    go = f'<p class="sc-go">{go}</p>' if go else ""
    return f'<article class="sc-card"><h3>{escape(title)}</h3>{label}{body}{go}</article>'


def cards(items, columns: str = "two") -> str:
    return f'<div class="sc-cards sc-{columns}">{"".join(items)}</div>'


def choices(param: str, style: str, label: str, panels, first: str = "") -> str:
    """One panel at a time, chosen from a list. panels: (id, label, html). choices.js adds the controls and keeps
    ?param=id in the address. style: tabs (a row), list (beside the panel) or steps (a list with previous and next).
    `first` opens at the start instead of the first panel. Without JavaScript every panel shows, so each needs its own heading."""
    body = "".join(f'<section class="sc-panel" id="{param}-{key}" data-id="{key}" data-label="{escape(name)}">{html}</section>'
                   for key, name, html in panels)
    return (f'<div class="sc-choices" data-param="{param}" data-style="{style}" '
            f'data-first="{first}" data-label="{escape(label)}">{body}</div>')


def flow(stages) -> str:
    return f'<ol class="sc-flow">{"".join(f"<li><span>{escape(s)}</span></li>" for s in stages)}</ol>'


def markdown(text: str) -> str:
    """The Markdown the pinned provider documents use: paragraphs, bullets and tables with inline HTML lists."""
    def cell(value: str) -> str:
        return re.sub(r"&lt;(/?(?:ul|li|br))&gt;", r"<\1>", inline(value.strip()))
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.splitlines()
        if lines[0].startswith("|"):
            split = [[cell(c) for c in line.strip().strip("|").split("|")] for line in lines]
            heads = [re.sub(r"<[^>]+>", "", h) for h in split[0]]
            out.append(table(heads, split[2:], markup=True))
        elif lines[0].startswith("- "):
            out.append(bullets(cell(b) for b in re.split(r"\n- ", "\n" + block)[1:]))
        else:
            out.append(f"<p>{cell(' '.join(lines))}</p>")
    return "".join(out)


def svg(spec: dict, layout: str) -> str:
    width, height, places = spec[layout]
    marker = f"arrow-{spec['name']}-{layout}"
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


def figure(spec: dict, caption: str) -> str:
    """A diagram drawn twice: "wide" for desktop and "tall" for phones, so its text stays readable on both."""
    return (f'<figure class="sc-figure">{svg(spec, "wide")}{svg(spec, "tall")}'
            f"<figcaption>{caption}</figcaption></figure>")
