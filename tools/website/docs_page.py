"""Docs, repos and skills."""
from html import escape

from showcase.content import FRAMEWORKS, GH
from tools.website.parts import bullets, card, cards, details

LABELS = {"e2a-framework": "Governed runtime", "e2a-orchestration": "Adaptive evidence loop",
          "a2c-framework": "Application generation", "e2a-managed-providers": "Managed bindings",
          "capability-oriented-dsa": "Algorithms"}


def frameworks(arg: str) -> str:
    out = []
    for f in FRAMEWORKS:
        links = [f'<a href="{GH}/{path}">{escape(label)}</a>' for label, path in f["docs"]]
        more = details("More architecture documents", bullets(links[1:])) if links[1:] else ""
        out.append(card(f["name"], f'<p>{escape(f["what"])}</p>{more}', LABELS[f["name"]],
                        f'{links[0]} · <a href="{GH}/{f["name"]}">Repository</a>'))
    return cards(out)


COMPONENTS = {"frameworks": frameworks}
