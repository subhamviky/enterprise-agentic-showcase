import pandas as pd
import streamlit as st

from showcase.content import FLOW_DOT, SYNTHETIC_LINES, WRITE_OFF_LIMIT
from showcase.store import recording
from showcase.ui import header

header("Financial workflows", "replay", "cloud_scenario",
       "Follow one order from payment to a closed reconciliation exception. These are the results of a 14-step "
       "scenario that ran against the deployed services. Each step passed.")
st.graphviz_chart(FLOW_DOT, width="stretch")

rec = recording("cloud_scenario")
steps = rec["steps"]
st.subheader("Step through the run")
n = st.slider("Step", 1, len(steps), 1, key="wf_step")
cur = steps[n - 1]
with st.container(border=True):
    st.markdown(f"**Step {cur['step']} · {cur['title']}**  :green-badge[PASS]")
    if cur["detail"]:
        st.code(cur["detail"], language=None, wrap_lines=True)
st.caption(f"Correlation id of the run: {rec['correlation_id']}. A correlation id lets one request be followed "
           "through every service's logs.")
with st.expander("All steps"):
    st.dataframe(pd.DataFrame(steps).rename(columns={"step": "Step", "title": "What was checked", "detail": "Result"}),
                 hide_index=True, width="stretch")

st.subheader("Try it: how reconciliation sees a statement (synthetic)")
st.write("Each bank line is compared with a settlement. Change the policy limit and see which differences could be "
         "closed by a write-off. Nothing is saved.")
limit = st.number_input("Write-off limit (EUR)", 0.0, 5000.0, float(WRITE_OFF_LIMIT), 10.0, key="wf_limit")
rows = []
for r in SYNTHETIC_LINES:
    if r["settlement"] == "—":
        outcome, diff = "No settlement found: stays an exception", None
    else:
        diff = float(r["settlement amount"]) - float(r["bank amount"])
        outcome = ("MATCHED" if diff == 0 else
                   "Short by %.2f: a write-off can be proposed (needs a second person)" % diff if diff <= limit else
                   "Short by %.2f: above the limit, no proposal" % diff)
    rows.append({**r, "difference": diff, "outcome": outcome})
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
