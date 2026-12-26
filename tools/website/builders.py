"""The interactive pages: the algorithm questions and the three builders. The tools themselves are in showcase/tools/."""
from html import escape
import json

from showcase import algorithms as al, api_schema as api, config_schema as cs, request_schema as rs
from showcase.tools import opened, tool as find
from tools.website.parts import choices, table


def tool(arg: str) -> str:
    """One tool at its first starting point, already worked out. tool.js makes it interactive."""
    module = find(arg)
    first = opened(arg, next(iter(module.STARTS)))
    links = escape(json.dumps(module.STARTS))
    params = list(dict.fromkeys(p for link in module.STARTS.values() for p in link))
    return (f'<div class="sc-builder" data-tool="{arg}" data-opens="{params[0]}" data-params="{" ".join(params)}" '
            f'data-links="{links}" data-state="{escape(first["state"])}">'
            f'<div class="sc-form">{first["form"]}</div><div class="sc-result">{first["out"]}</div>'
            '<p class="sc-state" role="status"></p><noscript>Editing needs JavaScript. This is the first example, already '
            "worked out.</noscript></div>")


def questions(arg: str) -> str:
    """The business questions as buttons; tool.js opens the one chosen and marks it."""
    return ('<div class="sc-pick sc-asks" data-for="algorithms">' + "".join(
        f'<button type="button" data-start="{i}" aria-pressed="{"true" if n == 0 else "false"}">'
        f'<small>{escape(q["area"])}</small> {escape(q["title"])}</button>'
        for n, (i, q) in enumerate(al.QUESTIONS.items())) + "</div>")


def algorithm_source(arg: str) -> str:
    src = al.source()
    return (f'<p class="sc-small">Runs capability-oriented-dsa\'s zero-dependency standalone edition at '
            f'<a href="{al.GH}/tree/{src["commit"]}">{src["commit"][:7]}</a> in your browser; a pinned copy checked against '
            f'that commit. Synthetic data only; nothing is stored. <a href="{al.GH}">Repository</a> · '
            f'<a href="{al.pinned_url("docs/enterprise-bridge.md")}">Enterprise bridge</a> · '
            f'<a href="{al.pinned_url("docs/vocabulary.md")}">Vocabulary</a></p>')


def dense(html: str) -> str:
    """A long table that stays short on a phone: each row becomes a line or two."""
    return html.replace('class="sc-table"', 'class="sc-table sc-dense"')


def algorithm_catalogue(arg: str) -> str:
    rows = al.catalogue()
    structures = sorted({r["Structure"] for r in rows})
    capabilities = sorted({r["Capability"] for r in rows})
    counts = [[s, *(sum(r["Structure"] == s and r["Capability"] == c for r in rows) or "" for c in capabilities)]
              for s in structures]
    columns = [c for c in rows[0] if c != "Structure"]
    used = sorted({" / ".join(q["op"]) for q in al.QUESTIONS.values()})
    return (f"<p>The kernel registers <strong>{len(rows)} governed operations</strong> over <strong>{len(structures)} "
            f"structures</strong> and <strong>{len(capabilities)} capabilities</strong>. Each has a descriptor: its cost, "
            "whether it changes state, and the preconditions checked before the algorithm runs.</p>"
            + dense(table(["Structure", *(c.capitalize() for c in capabilities)], counts))
            + choices("structure", "tabs", "Structure", [
                (s.lower(), s, f"<h3>{s}</h3>" + dense(table(columns, [[r[c] for c in columns] for r in rows if r["Structure"] == s])))
                for s in structures], first="sequence")
            + f'<p class="sc-small">Used by the business questions: {escape(", ".join(used))}</p>')


def request_source(arg: str) -> str:
    src = rs.source()
    return (f'<p class="sc-small">Schema: a2c-framework {src["release"]} · commit <a href="{src["url"]}">{src["commit"][:7]}'
            f'</a> · schema version {rs.document()["schema_version"]} · checked against A2C\'s code by its '
            "<code>smoke_test_request_schema</code>.</p>")


def config_source(arg: str) -> str:
    src = cs.source()
    return (f'<p class="sc-small">Schema: e2a-framework {src["release"]} · commit <a href="{src["url"]}">{src["commit"][:7]}'
            f'</a> · {len(cs.keys())} keys in {len(cs.document()["groups"])} groups · checked against E2A\'s code by its '
            "<code>tests/test_config_schema.py</code>.</p>")


def api_source(arg: str) -> str:
    pins = " · ".join(f'{escape(s["label"])} <a href="https://github.com/{s["repo"]}/tree/{s["commit"]}/{s["service"]}/api">'
                      f'{s["commit"][:7]}</a>' for s in api.services())
    return ("<p class=\"sc-small\">Each service's own contract test proves its document is the service's and that every "
            f"example is accepted by its route. Pins: {pins}.</p>")


COMPONENTS = {f.__name__: f for f in (tool, questions, algorithm_source, algorithm_catalogue, request_source, config_source,
                                      api_source)}
