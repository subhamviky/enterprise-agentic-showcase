"""Ask the real assistant code on your own machine: `streamlit run local_app.py`. See "Run it locally" on the website.

It needs requirements-live.txt. Everything stays in memory: synthetic stand-in services and a simulated model.
"""
import streamlit as st

from showcase.format import short_ids
from showcase.store import interaction
from tools.website.pages import SITE

st.set_page_config(page_title="Ask the finance assistant", page_icon=":material/smart_toy:", layout="wide")
st.title("Ask the finance assistant")
st.markdown(":green-badge[Live · local] All data is synthetic. Nothing here writes to a database or calls a cloud service.")
st.write("The real assistant code, running on your machine, against synthetic stand-in services and a simulated model. "
         f"The same rules apply as in the [recordings]({SITE}finance-assistant/): roles, approvals, firewall, tenant checks.")
try:
    from genai_assistant_service.services.assistant import AssistantService
    from genai_assistant_service.standins.landscape import Landscape
    from genai_assistant_service.tools.catalog import tools
except ImportError:
    st.info("This app needs the assistant package. Install it, then start the app again:")
    st.code("pip install -r requirements-live.txt", language="bash")
    st.caption("Needs Python 3.12+ and access to GitHub.")
    st.stop()

PEOPLE = {"Ana · investigator": ("ana@acme.example", "investigator"),
          "Bo · finance-approver": ("bo@acme.example", "finance-approver"),
          "Vic · viewer": ("vic@acme.example", "viewer"),
          "Ana again · investigator (the same person who proposed)": ("ana@acme.example", "investigator")}

SCENARIOS = {"investigate": "Investigate", "explain-flag": "Flagged", "propose": "Propose", "over-limit": "Over limit",
             "injection": "Injection", "unsupported": "Off-topic", "no-entitlement": "Viewer"}
_WHO = {}
for _label, (_u, _r) in PEOPLE.items():
    _WHO.setdefault((_u, _r), _label)


def load_example(item_id: str) -> None:
    rec = interaction(item_id)
    st.session_state.live_who = _WHO[(rec["who"]["user"], rec["who"]["role"])]
    st.session_state.live_text = rec["request"]["text"]


def fresh() -> None:
    world = Landscape()
    st.session_state.live = {"world": world, "svc": AssistantService(tools=tools(transports=world.transports())),
                             "log": [], "approvals": {}}


if "live" not in st.session_state:
    fresh()
live = st.session_state.live
world, svc = live["world"], live["svc"]

st.session_state.setdefault("live_text", "")
who = st.radio("Signed in as", list(PEOPLE), horizontal=True, key="live_who")
user, role = PEOPLE[who]
st.caption("Bank lines in this synthetic world: L-1001 (short 12.50), L-1002, L-1003 (short 300.00, above the "
           "250.00 write-off limit). Your session only; nothing is saved.")
st.markdown("**Start from a recorded scenario**, then change the question or the person:")
cols = st.columns(len(SCENARIOS))
for col, (item_id, label) in zip(cols, SCENARIOS.items()):
    col.button(label, key=f"ex_{item_id}", on_click=load_example, args=(item_id,), help=interaction(item_id)["title"],
               width="stretch")
text = st.text_input("Ask", key="live_text")
c1, c2 = st.columns([1, 5])
if c1.button("Ask", type="primary", disabled=not text):
    try:
        r = svc.ask(text, "acme", user, role, None)
        live["log"].append({"who": who, "text": text, "response": r})
        if r.get("approval_id"):
            live["approvals"][r["approval_id"]] = r["proposal"]
    except Exception as e:
        live["log"].append({"who": who, "text": text, "error": f"{type(e).__name__}: {e}"})
if c2.button("Reset the synthetic world"):
    fresh()
    st.rerun()

for approval_id, proposal in list(live["approvals"].items()):
    with st.container(border=True):
        st.markdown(f"**Waiting for approval** · {proposal['action']} {proposal['amount']} {proposal['currency']}")
        st.caption(proposal["reason"])
        a, r_ = st.columns(2)
        for col, label in ((a, "Approve"), (r_, "Reject")):
            if col.button(f"{label} as {who}", key=f"{label}_{approval_id}_{len(live['log'])}"):
                try:
                    fn = svc.approve if label == "Approve" else svc.reject
                    out = fn(approval_id, "acme", user, role)
                    live["log"].append({"who": who, "text": f"{label} {approval_id[:8]}", "response": out})
                    live["approvals"].pop(approval_id, None)
                except Exception as e:
                    live["log"].append({"who": who, "text": f"{label} {approval_id[:8]}",
                                        "error": f"{type(e).__name__}: {e}"})
                st.rerun()

st.metric("Ledger postings in this session", len(world.posted()))
for entry in reversed(live["log"]):
    st.chat_message("user").write(f"{entry['who']}: {entry['text']}")
    if "error" in entry:
        st.error(f"Refused: {entry['error']}")
    else:
        with st.chat_message("assistant"):
            st.write(short_ids(entry["response"]["answer"]))
            st.caption(f"Status {entry['response']['status']}")
