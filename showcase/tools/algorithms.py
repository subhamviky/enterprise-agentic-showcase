"""Business questions answered by the pinned capability-oriented-dsa kernel, on data the reader can edit."""
from __future__ import annotations

import json

from showcase import algorithms as al
from showcase.algorithm_inputs import BREAK, DEFAULTS, InputError, number, table_rows
from showcase.tools import html as h

LABELS = {
    "band": "Scale table: upper limit, rate (one band per line)",
    "order": "Dependencies: A -> B means A is calculated before B",
    "scope": "Hierarchy: parent, child (use - for the top level)",
    "route": "Lanes: from, to, cost",
    "urgent": "Work items: due date, item",
    "dupes": "Customer records: id, e-mail, phone (records sharing an e-mail or a phone are the same party)",
    "periods": "Validity periods: start, end (as YYYYMMDD)",
    "prefix": "Values (comma-separated)",
}
FIRST = {"qty": "350", "left": "PLANT_1000", "right": "PLANT_3000", "from": "HAMBURG", "to": "WARSAW", "k": "3",
         "prefix": "CAR"}
STARTS = {**{q: {"question": q} for q in al.QUESTIONS}, **{f"{q}.refused": {"question": q} for q in BREAK}}


def start(start_id: str) -> dict:
    question, _, broken = start_id.partition(".")
    text = DEFAULTS[question]
    return {"question": question, "broken": bool(broken), "text": BREAK[question][1](text) if broken else text, **FIRST}


def _choose(state: dict, key: str, label: str, values: list[str], fallback: int) -> str:
    if state[key] not in values:
        state[key] = values[fallback]
    return h.wrap(key, label, h.select(key, [(v, v) for v in values], state[key]))


def _answer(state: dict) -> tuple[str, dict]:
    """The extra controls this question needs, and the kernel's result."""
    question, text = state["question"], state["text"]
    if question == "band":
        extra = h.wrap("qty", "Quantity", h.text("qty", state["qty"], mode="decimal"))
        scale = [(number(a, n), number(b, n)) for n, (a, b) in enumerate(table_rows(text, 2, "upper limit, rate"), 1)]
        try:
            quantity = float(state["qty"])
        except ValueError:
            raise InputError(f"The quantity {state['qty']!r} is not a number") from None
        return extra, al.band_lookup(scale, quantity)
    if question == "order":
        return "", al.calculation_order([(a, b) for a, b in table_rows(text, 2, "A -> B")])
    if question == "scope":
        rows = [(None if p == "-" else p, c) for p, c in table_rows(text, 2, "parent, child")]
        nodes = [c for _, c in rows]
        extra = _choose(state, "left", "Unit", nodes, 0) + _choose(state, "right", "Other unit", nodes, -1)
        return extra, al.shared_scope(rows, state["left"], state["right"])
    if question == "route":
        lanes = [(s, t, number(w, n)) for n, (s, t, w) in enumerate(table_rows(text, 3, "from, to, cost"), 1)]
        places = sorted({p for s, t, _ in lanes for p in (s, t)})
        extra = _choose(state, "from", "From", places, 0) + _choose(state, "to", "To", places, 0)
        return extra, al.cheapest_route(lanes, state["from"], state["to"])
    if question == "urgent":
        items = [(d, i) for d, i in table_rows(text, 2, "due date, item")]
        counts = [str(n) for n in range(1, len(items) + 1)]
        return _choose(state, "k", "How many", counts, -1), al.most_urgent(items, int(state["k"]))
    if question == "dupes":
        return "", al.duplicate_groups([tuple(r) for r in table_rows(text, 3, "id, e-mail, phone")])
    if question == "periods":
        return "", al.overlapping_periods([(int(number(a, n)), int(number(b, n)))
                                           for n, (a, b) in enumerate(table_rows(text, 2, "start, end"), 1)])
    extra = h.wrap("prefix", "The user has typed", h.text("prefix", state["prefix"]))
    return extra, al.value_help([w.strip() for w in text.split(",") if w.strip()], state["prefix"].upper())


def show(state: dict, name: str | None = None, value=None) -> dict:
    if name == "text" or name in FIRST:
        state[name] = str(value)
    question = state["question"]
    q = al.QUESTIONS[question]
    try:
        extra, result = _answer(state)
        problem = ""
    except InputError as error:
        extra, result, problem = "", None, str(error)
    form = [f'<p class="sc-small">{h.escape(q["area"])}</p>']
    if question in BREAK:
        form.append(h.bar(h.start("Undo: back to the first data", question) if state["broken"]
                          else h.start(f"See it refused: {BREAK[question][0]}", f"{question}.refused")))
    form.append(h.wrap("text", LABELS[question], h.area("text", state["text"], rows=8), error=problem))
    form.append(extra)
    if result is None:
        return {"form": "".join(form), "out": h.message("warn", h.escape(problem)), "summary": problem}
    kind = {"SUCCESS": "good", "NOT_FOUND": "info"}.get(result["status"], "bad")
    structure, capability, operation = q["op"]
    d = al.descriptor(structure, capability, operation)
    governed = {"status": result["status"], "data": result["data"], "errors": result["errors"],
                **({"metrics": result["metrics"]} if result["metrics"] else {})}
    call = (f'DSAFacade().execute(structure_type="{structure}", capability="{capability}",\n'
            f'                    operation="{operation}", state=..., config={{"validation_mode": "result"}})')
    out = (h.message(kind, f'<strong>{h.escape(result["answer"])}</strong>')
           + h.code("The governed result", json.dumps(governed, indent=2, default=str))
           + f"<p><strong>The call:</strong> <code>{structure} / {capability} / {operation}</code></p>"
           + f'<p><strong>Cost:</strong> time {h.escape(d["time"])} · space {h.escape(d["space"])} · '
           + ("changes state" if d["mutates"] else "read-only") + "</p>"
           + "<p><strong>Checked before it runs:</strong> "
           + h.escape("; ".join(d["preconditions"]) or "no precondition") + "</p>"
           + (f'<p><strong>Promised after:</strong> {h.escape("; ".join(d["postconditions"]))}</p>'
              if d["postconditions"] else "")
           + h.code("In Python", call))
    return {"form": "".join(form), "out": out, "summary": result["answer"]}
