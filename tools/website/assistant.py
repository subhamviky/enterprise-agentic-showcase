"""Finance AI assistant, Guardrails and Run it locally: everything here is read from data/recordings/."""
from html import escape

from showcase.content import CONTROL_CHECKS, EVIDENCE, TAKEAWAYS
from showcase.format import full_ids, short_ids
from showcase.store import interaction, recording
from tools.website import pages
from tools.website.parts import choices, code, data, details, table

CASES = ("investigate", "explain-flag", "explain-order", "unsupported", "injection", "no-entitlement", "over-limit",
         "dependency-down")
APPROVAL = (("propose", "1 Propose"), ("self-approve", "2 Proposer tries to approve"),
            ("approve", "3 Second person approves"), ("approve-again", "4 Same approval replayed"))


def metrics(items) -> str:
    return f'<ul class="sc-metrics">{"".join(f"<li><strong>{v}</strong> {escape(k)}</li>" for k, v in items)}</ul>'


def show(item: dict, heading: str) -> str:
    """One recorded exchange: who asked what, what came back, and what it touched."""
    asked = short_ids(item["request"].get("text") or f"Decide approval {item['request'].get('approval_id')}")
    out = [f"<h3>{escape(heading)}</h3>",
           f'<p class="sc-small">Signed in as <code>{escape(item["who"]["user"])}</code> · role '
           f'<code>{escape(item["who"]["role"])}</code></p>',
           f'<p class="sc-say sc-ask"><span class="sc-by">Request</span>{escape(asked)}</p>']
    if item["error"]:
        out.append(f'<p class="sc-say sc-no"><span class="sc-by">Refused ({escape(item["error"]["type"])})</span>'
                   f'{escape(short_ids(item["error"]["message"]))}</p>')
    else:
        r = item["response"]
        if item["id"] in TAKEAWAYS:
            out.append(f'<p class="sc-key"><strong>In short:</strong> {escape(TAKEAWAYS[item["id"]][0])}</p>')
        status = f"Status {r['status']}" + (" · degraded" if r.get("degraded") else "")
        kind = "sc-no" if r["status"] == "REFUSED" else "sc-answer"
        out.append(f'<div class="sc-say {kind}"><span class="sc-by">Assistant · {escape(status)}</span>'
                   f'<p>{escape(short_ids(r["answer"]))}</p>')
        if r.get("citations"):
            cited = ", ".join(f"<code>{escape(c.split(':')[0])}</code>" for c in r["citations"])
            out.append(f"<p><strong>Cited records:</strong> {cited}</p>")
        out.append("</div>")
        for key, label in (("proposal", "The proposal"), ("receipt", "The receipt")):
            if r.get(key):
                out.append(f'<p class="sc-small">{label}</p>{data(r[key])}')
        if ids := full_ids(r["answer"]):
            out.append(details(f"Full record ids ({len(ids)}; shortened above)", code("\n".join(ids))))
    out.append(metrics([("Records read", item["reads"]), ("Write calls", item["writes"]),
                        ("Ledger postings", item["new_postings"])]))
    out.append(f'<p>{escape(item["explain"])}</p>{details("Raw recording", data(item))}')
    return "".join(out)


def assistant_cases(arg: str) -> str:
    return choices("case", "list", "Scenario", [(i, interaction(i)["title"], show(interaction(i), interaction(i)["title"]))
                                                for i in CASES])


def assistant_approval(arg: str) -> str:
    panels, posted = [], 0
    for item_id, label in APPROVAL:
        item = interaction(item_id)
        posted += item["new_postings"]
        panels.append((item_id, label, show(item, label) + f"<p><strong>Ledger postings so far: {posted}</strong></p>"))
    return choices("step", "steps", "Step", panels)


def assistant_adaptive(arg: str) -> str:
    panels = []
    for n, turn in enumerate(recording("adaptive_conversation")["turns"], 1):
        body = [f'<h3>{escape(turn["label"])}</h3><p><strong>Status</strong> {turn["status"]}</p>']
        if turn["sources"]:
            body.append(f'<p><strong>Sources</strong> {", ".join(turn["sources"])}</p>')
        if turn.get("adjustment"):
            body.append(data(turn["adjustment"]))
        if turn.get("readback"):
            body.append('<p class="sc-key">Verified ledger readback</p>')
        body.append(metrics([("Ledger postings", turn["ledger_postings"])]))
        panels.append((str(n), f'{n} {turn["label"]}', "".join(body)))
    return choices("turn", "steps", "Conversation step", panels)


ENGINEERING_NOTES = (
    ("corrections", "The first edit failed its acceptance test. The workflow restored it and verified a corrected edit."),
    ("stale_context_rejected", "The reviewed specification changed the commit. Investigation now requires a fresh snapshot."),
    ("committed", "A fresh session recovered the committed verification record."),
    ("verified", "The answer passed its offline evidence check."),
)


def assistant_engineering(arg: str) -> str:
    panels = []
    for n, step in enumerate(recording("engineering_aidlc")["steps"], 1):
        body = [f'<h3>{escape(step["label"])}</h3><p><strong>Execution mode</strong> {escape(step["mode"])}</p>']
        if step.get("capability_id"):
            body.append(f'<p><strong>Logical capability</strong> <code>{step["capability_id"]}</code> '
                        f'v{step["capability_version"]}</p>')
        shown = [(label, step[key]) for key, label in (
            ("model_calls", "Model calls"), ("checks", "Verification checks passed"), ("current_fee", "Synthetic fixed fee"))
            if key in step]
        body.append(metrics(shown) if shown else "")
        body += [f'<p class="sc-key">{note}</p>' for key, note in ENGINEERING_NOTES if step.get(key)]
        if "conversation_version" in step:
            body.append(f'<p>Conversation version {step["conversation_version"]} after refreshing repository evidence.</p>')
        if "draft_version" in step:
            body.append(f'<p>Draft version {step["draft_version"]}. The committed specification has not changed.</p>')
        panels.append((str(n), f'{n} {step["label"]}', "".join(body)))
    return choices("task", "steps", "Engineering step", panels)


def case_link(item_id: str, text: str) -> str:
    tab, param = ("ask", "case") if item_id in CASES else ("approval", "step")
    return f'<a href="{pages.link("finance-assistant", f"tab={tab}&amp;{param}={item_id}")}">{escape(text)}</a>'


def controls(arg: str) -> str:
    """Each control with the recorded attempt to break it, linked to the full recording."""
    rows = []
    for name, item_id, claim in CONTROL_CHECKS:
        i = interaction(item_id)
        outcome = (f"Refused: {i['error']['message']}" if i["error"] else f"{i['response']['status']}: {i['response']['answer']}")
        rows.append([f"<strong>{escape(name)}</strong>", escape(claim), escape(short_ids(outcome)), i["writes"],
                     i["new_postings"], case_link(item_id, "See the attempt")])
    return table(["Control", "Claim", "Recorded outcome", "Writes", "Postings", "Recording"], rows, markup=True)


def evidence_categories(arg: str) -> str:
    return table(["Category", "Meaning"], EVIDENCE)


def local_examples(arg: str) -> str:
    """The questions the local page starts from, with their recorded results."""
    ids = ("investigate", "explain-flag", "propose", "over-limit", "injection", "unsupported", "no-entitlement")
    rows = []
    for i in map(interaction, ids):
        rows.append([escape(i["title"]), escape(short_ids(i["request"]["text"])),
                     f'{escape(i["who"]["user"].split("@")[0].title())} · {escape(i["who"]["role"])}',
                     case_link(i["id"], "Recorded result")])
    return table(["Scenario", "Question", "Signed in as", "What happened"], rows, markup=True)


COMPONENTS = {f.__name__: f for f in (assistant_cases, assistant_approval, assistant_adaptive, assistant_engineering,
                                      controls, evidence_categories, local_examples)}
