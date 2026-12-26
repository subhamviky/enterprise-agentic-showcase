"""The four levels of evidence, and what each page rests on. To change a page's label, change its entry in PAGE_LEVELS.

The label says how far something has been proven. The other label (Explore, Replay, Runs in your browser, Live) says
what kind of page it is. A recorded run always says which kind of model answered.
"""
from html import escape

from tools.website.pages import link

# level: (name, what it shows, what it does not show)
LEVELS = {
    "design": ("Design intent", "Described in a document or read in the source code.", "That it runs."),
    "tested": ("Tested", "Automated tests ran the code, with prepared inputs and no live model.", "How real services or a real model behave."),
    "recorded": ("Recorded run", "The code ran and its output was kept. The label says whether the model was live or simulated.",
                 "That it would go the same way today, or under load."),
    "production": ("Production", "Real users and real data, over time.", ""),
}
NOT_HERE = "None here. Nothing in this showcase runs in production."

# page: (level, the kind of model or run, what the label refers to). The overview and the evidence page show the levels.
PAGE_LEVELS = {
    "docs": ("design", "", "Links to design documents and code; each repository holds its own evidence."),
    "run-locally": ("tested", "simulated model", "CI runs this local app with the real assistant code."),
    "payments-reconciliation": ("recorded", "simulated model", "Deployed services on Google Cloud."),
    "finance-assistant": ("recorded", "simulated model", "The assistant's own code, with stand-in services."),
    "agent-patterns": ("tested", "", "CI runs the examples. Two dated runs, one on Cloud Run and one with a live model, are described below."),
    "guardrails": ("recorded", "simulated model", "The assistant's own code, with stand-in services."),
    "framework-studio": ("design", "", "Read from the source at fixed commits. Entries backed by a test or a run say so in their own label."),
    "managed-providers": ("design", "", "Read from the provider profiles and design documents. No service is called."),
    "capability-algorithms": ("tested", "", "The library's own code, run in your browser. No model is involved."),
    "request-builder": ("tested", "", "The rules come from a fixed copy of the request schema. Nothing is built."),
    "config-builder": ("tested", "", "The rules come from a fixed copy of the configuration rules. Nothing is connected."),
    "api-builder": ("tested", "", "The rules come from fixed copies of the services' API documents. Nothing is sent."),
    "reading-guide": ("design", "", "Links to design documents; each repository holds its own evidence."),
    "ai-assisted-sdlc": ("recorded", "offline replay of a model", "A trial on three pull requests and a comparison of 40 changes."),
}


def level(name: str, detail: str = "") -> str:
    text = LEVELS[name][0] + (f" · {detail}" if detail else "")
    return f'<span class="sc-level sc-l-{name}">{escape(text)}</span>'


def page_level(slug: str) -> str:
    name, detail, note = PAGE_LEVELS[slug]
    return (f'<p class="sc-proof"><strong>Evidence</strong> {level(name, detail)} {escape(note)} '
            f'<a href="{link("evidence")}#four-levels-of-evidence">What the levels mean</a></p>')


def levels(arg: str) -> str:
    """{{ levels }}: the four levels side by side, from weakest to strongest."""
    out = []
    for name, (_, shows, not_shown) in LEVELS.items():
        body = f"<p><strong>{NOT_HERE}</strong></p>" if name == "production" else f"<p>{escape(shows)}</p><p><strong>Does not show:</strong> {escape(not_shown)}</p>"
        out.append(f"<li>{level(name)}{body}</li>")
    return f'<ol class="sc-levels">{"".join(out)}</ol>'
