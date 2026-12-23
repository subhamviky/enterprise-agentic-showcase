"""Capability-oriented algorithms: business questions answered live by the pinned capability-oriented-dsa kernel.

Every answer comes from DSAFacade.execute(...) in the pinned standalone edition (showcase/algorithms.py),
run in this app's process on synthetic data you can edit. First by business question, then by
structure and algorithm.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from showcase import algorithms as al
from showcase.ui import header

header("Capability-oriented algorithms", "live",
       intro="Everyday enterprise questions (a rate band, a calculation order, an approval scope) are classical "
             "data structures and algorithms underneath. Pick a question, edit the synthetic data, and the "
             "governed kernel answers: it checks its preconditions first and reports a miss or a refusal as an "
             "outcome with a stable code, never a silent wrong answer.")
src = al.source()
st.caption(f"Runs capability-oriented-dsa's zero-dependency standalone edition at "
           f"[{src['commit'][:7]}]({al.GH}/tree/{src['commit']}) in this app's process; a pinned copy checked "
           "against that commit. Synthetic data only; nothing is stored. "
           f"[Repository]({al.GH}) · [Enterprise bridge]({al.pinned_url('docs/enterprise-bridge.md')}) · "
           f"[Vocabulary]({al.pinned_url('docs/vocabulary.md')})")


# ---------------------------------------------------------------------------- input parsing
class InputError(ValueError):
    pass


def _rows(text: str, parts: int, label: str) -> list[list[str]]:
    rows = []
    for n, line in enumerate(text.strip().splitlines(), 1):
        if not line.strip():
            continue
        cells = [c.strip() for c in line.replace("->", ",").split(",")]
        if len(cells) != parts:
            raise InputError(f"Line {n}: expected {label}")
        rows.append(cells)
    if not rows:
        raise InputError("Enter at least one line")
    return rows


def _num(value: str, n: int) -> float:
    try:
        return float(value)
    except ValueError:
        raise InputError(f"Line {n}: {value!r} is not a number") from None


# Defaults (synthetic) and the edit that shows a refusal, per question.
DEFAULTS = {
    "band": "100, 5.00\n500, 4.20\n2000, 3.50",
    "order": "BASE_FREIGHT -> FUEL_SURCHARGE\nBASE_FREIGHT -> VOLUME_DISCOUNT\nFUEL_SURCHARGE -> TOTAL\n"
             "VOLUME_DISCOUNT -> TOTAL",
    "scope": "-, GROUP\nGROUP, EMEA\nEMEA, DE\nEMEA, FR\nDE, PLANT_1000\nDE, PLANT_2000\nFR, PLANT_3000",
    "route": "HAMBURG, HANNOVER, 1\nHAMBURG, BERLIN, 4\nHANNOVER, BERLIN, 2\nBERLIN, WARSAW, 5\nHANNOVER, WARSAW, 9",
    "urgent": "2027-01-15, INV-7\n2027-01-02, INV-3\n2027-02-01, INV-9\n2027-01-05, INV-1\n2027-01-20, INV-4",
    "dupes": "C1, ana@example.com, +49 30 1001\nC2, a.lee@example.com, +49 30 1001\nC3, ana@example.com, \n"
             "C4, bo@example.com, +49 40 2002",
    "periods": "20270101, 20270630\n20270401, 20271231\n20280101, 20281231",
    "prefix": "CARRIER, CARGO, CASH, CREDIT NOTE, CARRIER INVOICE, CUSTOMS",
}
BREAK = {
    "band": ("Swap the first two rows (table no longer sorted)", lambda t: "\n".join(
        (lambda ls: [ls[1], ls[0], *ls[2:]])(t.strip().splitlines()))),
    "order": ("Add TOTAL -> BASE_FREIGHT (a circular dependency)", lambda t: t.rstrip() + "\nTOTAL -> BASE_FREIGHT"),
    "route": ("Add a lane with a negative cost", lambda t: t.rstrip() + "\nBERLIN, LEIPZIG, -3"),
    "periods": ("Add a period that ends before it starts", lambda t: t.rstrip() + "\n20290601, 20290101"),
}


def _show(result: dict, question: dict) -> None:
    status = result["status"]
    (st.success if status == "SUCCESS" else st.info if status == "NOT_FOUND" else st.error)(
        f"**{result['answer']}**")
    left, right = st.columns(2)
    with left.container(border=True):
        st.markdown("**The governed result**")
        st.json({"status": status, "data": result["data"], "errors": result["errors"],
                 **({"metrics": result["metrics"]} if result["metrics"] else {})}, expanded=True)
    with right.container(border=True):
        structure, capability, operation = question["op"]
        d = al.descriptor(structure, capability, operation)
        st.markdown(f"**The call:** `{structure} / {capability} / {operation}`")
        st.markdown(f"**Cost:** time {d['time']} · space {d['space']} · "
                    f"{'changes state' if d['mutates'] else 'read-only'}")
        st.markdown("**Checked before it runs:** " + ("; ".join(d["preconditions"]) or "no precondition"))
        if d["postconditions"]:
            st.markdown("**Promised after:** " + "; ".join(d["postconditions"]))
        st.code(f'DSAFacade().execute(structure_type="{structure}", capability="{capability}",\n'
                f'                    operation="{operation}", state=..., config={{"validation_mode": "result"}})',
                language="python")


def question_page(qid: str) -> None:
    q = al.QUESTIONS[qid]
    st.markdown(f"#### {q['title']}")
    st.caption(q["area"])
    text = DEFAULTS[qid]
    broken = qid in BREAK and st.toggle(BREAK[qid][0], key=f"alg_break_{qid}")
    if broken:
        text = BREAK[qid][1](text)
    key = f"alg_in_{qid}_{int(broken)}"         # a new key when the toggle changes, so the edit shows
    try:
        if qid == "band":
            data = st.text_area("Scale table: upper limit, rate (one band per line)", text, key=key)
            scale = [(_num(a, n), _num(b, n)) for n, (a, b) in enumerate(_rows(data, 2, "upper limit, rate"), 1)]
            qty = st.number_input("Quantity", value=350.0, step=50.0, key="alg_qty")
            result = al.band_lookup(scale, qty)
        elif qid == "order":
            data = st.text_area("Dependencies: A -> B means A is calculated before B", text, key=key)
            result = al.calculation_order([(a, b) for a, b in _rows(data, 2, "A -> B")])
        elif qid == "scope":
            data = st.text_area("Hierarchy: parent, child (use - for the top level)", text, key=key)
            rows = [(None if p == "-" else p, c) for p, c in _rows(data, 2, "parent, child")]
            nodes = [c for _, c in rows]
            a, b = st.columns(2)
            left = a.selectbox("Unit", nodes, index=nodes.index("PLANT_1000") if "PLANT_1000" in nodes else 0,
                               key="alg_left")
            right = b.selectbox("Other unit", nodes, index=nodes.index("PLANT_3000") if "PLANT_3000" in nodes
                                else len(nodes) - 1, key="alg_right")
            result = al.shared_scope(rows, left, right)
        elif qid == "route":
            data = st.text_area("Lanes: from, to, cost", text, key=key)
            lanes = [(s, t, _num(w, n)) for n, (s, t, w) in enumerate(_rows(data, 3, "from, to, cost"), 1)]
            places = sorted({p for s, t, _ in lanes for p in (s, t)})
            a, b = st.columns(2)
            origin = a.selectbox("From", places, index=places.index("HAMBURG") if "HAMBURG" in places else 0,
                                 key="alg_from")
            dest = b.selectbox("To", places, index=places.index("WARSAW") if "WARSAW" in places else 0, key="alg_to")
            result = al.cheapest_route(lanes, origin, dest)
        elif qid == "urgent":
            data = st.text_area("Work items: due date, item", text, key=key)
            items = [(d, i) for d, i in _rows(data, 2, "due date, item")]
            k = st.slider("How many", 1, len(items), min(3, len(items)), key="alg_k")
            result = al.most_urgent(items, k)
        elif qid == "dupes":
            data = st.text_area("Customer records: id, e-mail, phone (records sharing an e-mail or a phone are the "
                                "same party)", text, key=key)
            result = al.duplicate_groups([tuple(r) for r in _rows(data, 3, "id, e-mail, phone")])
        elif qid == "periods":
            data = st.text_area("Validity periods: start, end (as YYYYMMDD)", text, key=key)
            result = al.overlapping_periods([(int(_num(a, n)), int(_num(b, n)))
                                             for n, (a, b) in enumerate(_rows(data, 2, "start, end"), 1)])
        else:
            data = st.text_area("Values (comma-separated)", text, key=key)
            prefix = st.text_input("The user has typed", "CAR", key="alg_prefix").upper()
            result = al.value_help([w.strip() for w in data.split(",") if w.strip()], prefix)
    except InputError as exc:
        st.warning(str(exc))
        return
    _show(result, q)


by_question, by_structure, why = st.tabs(["By business question", "By structure and algorithm",
                                          "Why a governed entry point"])

with by_question:
    ids = list(al.QUESTIONS)
    wanted = st.query_params.get("question")
    default = wanted if wanted in ids else "band"
    chosen = st.pills("Business question", ids, default=default, key="alg_question",
                      format_func=lambda i: f"{al.QUESTIONS[i]['area']}: {al.QUESTIONS[i]['title']}") or default
    question_page(chosen)

with by_structure:
    rows = pd.DataFrame(al.catalogue())
    st.markdown(f"The kernel registers **{len(rows)} governed operations** over "
                f"**{rows['Structure'].nunique()} structures** and **{rows['Capability'].nunique()} capabilities**. "
                "Each has a descriptor: its cost, whether it changes state, and the preconditions checked before "
                "the algorithm runs.")
    st.dataframe(rows.pivot_table(index="Structure", columns="Capability", values="Operation", aggfunc="count",
                                  fill_value=0), width="stretch")
    structures = sorted(rows["Structure"].unique())
    pick = st.selectbox("Structure", structures, index=structures.index("SEQUENCE"), key="alg_structure")
    st.dataframe(rows[rows["Structure"] == pick].drop(columns="Structure"), hide_index=True, width="stretch")
    used = {q["op"] for q in al.QUESTIONS.values()}
    st.caption("Used by the business questions: " + ", ".join(f"{s} / {c} / {o}" for s, c, o in sorted(used)))

with why:
    st.markdown("""
The algorithms are classical; none of them is new. What the governed layer adds is the contract enterprise
developers already rely on:

- **Preconditions are checked.** A binary search over an unsorted table returns a wrong answer without warning;
  the governed call refuses it with `PRECONDITION_FAILED`.
- **A miss is an outcome, not an exception.** `NOT_FOUND` comes back as a status you branch on, and for a band
  lookup it still carries the insertion point, which is the answer.
- **Stable error codes.** `PRECONDITION_FAILED`, `INVALID_INPUT` and the others are part of the contract, so a
  caller can handle them.
- **One entry point and a descriptor per operation.** Cost, state changes and conditions are declared, the same
  way E2A's base classes declare what each hook may do.
""")
    st.markdown("**Its limits, stated by the project:** in-memory state, no persistence and no audit trail; "
                "`tenant_id` is a label that isolates no data; idempotency records are process-local. At data "
                "scale, database indexes and hierarchy views are the right tools.")
