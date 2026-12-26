import pandas as pd
import streamlit as st

from showcase.content import CONTROL_CHECKS, EVIDENCE
from showcase.store import interaction
from showcase.ui import header

header("Guardrails and controls", "replay", "assistant_standins",
       "Controls are shown by what happens when they are tested: each row below is a recorded attempt and its outcome.")

st.subheader("Controls, tested")
rows = []
for name, item_id, claim in CONTROL_CHECKS:
    i = interaction(item_id)
    outcome = (f"Refused: {i['error']['message']}" if i["error"] else f"{i['response']['status']}: {i['response']['answer']}")
    rows.append({"Control": name, "Claim": claim, "Recorded outcome": outcome,
                 "Writes": i["writes"], "Postings": i["new_postings"]})
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

st.subheader("Why the design holds")
c1, c2 = st.columns(2)
with c1.container(border=True):
    st.markdown("**Local atomicity**")
    st.write("Within the settlement service, a payment and its ledger entries are one database transaction. They "
             "all happen or none do.")
with c2.container(border=True):
    st.markdown("**Distributed recovery**")
    st.write("Across services there is no shared transaction. Callers get a typed answer (POSTED, PENDING or "
             "REFUSED), replay with the same Idempotency-Key, and reconciliation catches whatever is left.")
c1, c2 = st.columns(2)
with c1.container(border=True):
    st.markdown("**Outbox**")
    st.write("The intent to publish an event is saved with the change. A relay publishes at least once, and "
             "consumers ignore repeats.")
with c2.container(border=True):
    st.markdown("**Safe retry by default**")
    st.write("Generated clients retry only calls marked idempotent, and only on retryable errors, within a budget.")

st.subheader("What this evidence does and does not claim")
st.table(pd.DataFrame(EVIDENCE, columns=["Category", "Meaning"]))
