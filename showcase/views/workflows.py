from decimal import Decimal

import pandas as pd
import streamlit as st

from showcase.matching import COLUMNS, MAX_ROWS, SAMPLE, classify, parse_csv, sample_csv

from showcase.content import FLOW_DOT, WRITE_OFF_LIMIT
from showcase.store import recording
from showcase.ui import header

header("Payments and reconciliation", "replay", "cloud_scenario",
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

st.subheader("Try it: how reconciliation sees a statement")
st.write("Edit the table, or upload your own CSV. Each bank line is compared with the settlement on its row, and "
         "differences are classified against the write-off limit. This runs in your browser session only: nothing is "
         "saved or sent anywhere. It is a simplified illustration, not the engine's matcher.")
limit = Decimal(str(st.number_input("Write-off limit (EUR)", 0.0, 100000.0, float(WRITE_OFF_LIMIT), 10.0, key="wf_limit")))
c1, c2 = st.columns([3, 2])
up = c1.file_uploader("Upload a CSV", type="csv", key="wf_upload",
                      help="Columns: " + ", ".join(COLUMNS) + ". Up to %d rows." % MAX_ROWS)
c2.download_button("Download a sample CSV", sample_csv(), "sample_statement.csv", "text/csv")
rows = [dict(zip(COLUMNS, r)) for r in SAMPLE]
if up is not None:
    try:
        rows = parse_csv(up.getvalue().decode("utf-8-sig"))
    except (ValueError, UnicodeDecodeError) as e:
        st.error(f"Could not use that file ({e}). Showing the sample instead.")
edited = st.data_editor(pd.DataFrame(rows, columns=COLUMNS), num_rows="dynamic", hide_index=True, width="stretch",
                        key="wf_editor_" + (up.file_id if up is not None else "sample"))
result = classify(edited.fillna("").astype(str).to_dict("records"), limit)
st.dataframe(pd.DataFrame(result), hide_index=True, width="stretch")
counts = pd.Series([r["outcome"].split(":")[0].split(" (")[0] for r in result]).value_counts()
if len(result):
    st.caption("  ·  ".join(f"{k}: {v}" for k, v in counts.items()))
