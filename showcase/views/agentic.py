import streamlit as st

from showcase.content import TAKEAWAYS
from showcase.format import full_ids, short_ids
from showcase.store import interaction, recording
from showcase.ui import header

raw_tab = (st.query_params.get("tab") or "ask").strip().lower()
if raw_tab == "adaptive":
    header("Finance GenAI Assistant — Interactive Replay", "replay", "assistant_standins",
           "Recorded offline simulation of the finance assistant: grounded evidence, a proposed adjustment, "
           "four-eyes approval and verified ledger readback. Synthetic data; simulated model.")
else:
    header("Finance AI assistant", "replay", "assistant_standins",
           "The finance assistant answers from records and proposes changes. These are the real responses from its own "
           "code, run on synthetic data with a simulated model, so they are the same every time.")

TABS = ("ask", "approval", "adaptive", "engineering")
TAB_LABELS = {
    "ask": "Ask the assistant",
    "approval": "A change that needs approval",
    "adaptive": "Adaptive conversation",
    "engineering": "Engineering AI-DLC",
}
raw = (st.query_params.get("tab") or "ask").strip().lower()
tab = raw if raw in TABS else "ask"
if st.query_params.get("tab") != tab:
    st.query_params["tab"] = tab
choice = st.radio(
    "Scenario group",
    options=list(TABS),
    format_func=lambda t: TAB_LABELS[t],
    index=list(TABS).index(tab),
    horizontal=True,
    key="agentic_tab_radio",
)
if choice != tab:
    st.query_params["tab"] = choice
    st.rerun()


def show(item: dict, key: str) -> None:
    st.markdown(f"**Signed in as** `{item['who']['user']}` · role `{item['who']['role']}`")
    st.chat_message("user").write(short_ids(item["request"].get("text") or f"Decide approval {item['request'].get('approval_id')}"))
    if item["error"]:
        st.error(f"Refused ({item['error']['type']}): {item['error']['message']}")
    else:
        r = item["response"]
        if item["id"] in TAKEAWAYS:
            st.success(TAKEAWAYS[item["id"]][0], icon=":material/lightbulb:")
        with st.chat_message("assistant"):
            st.write(short_ids(r["answer"]))
            ids = full_ids(r["answer"])
            if ids:
                with st.expander(f"Full record ids ({len(ids)}; shortened above)"):
                    st.code("\n".join(ids), language=None)
            st.caption(f"Status {r['status']}" + (" · degraded" if r.get("degraded") else ""))
            if r.get("citations"):
                st.markdown("**Cited records:** " + ", ".join(f"`{c.split(':')[0]}`" for c in r["citations"]))
            if r.get("proposal"):
                st.json(r["proposal"])
            if r.get("receipt"):
                st.json(r["receipt"])
    c = st.columns(3)
    c[0].metric("Records read", item["reads"])
    c[1].metric("Write calls", item["writes"])
    c[2].metric("Ledger postings", item["new_postings"])
    st.info(item["explain"])
    with st.expander("Raw recording"):
        st.json(item, expanded=False)


if choice == "ask":
    ids = ["investigate", "explain-flag", "explain-order", "unsupported", "injection", "no-entitlement",
           "over-limit", "dependency-down"]
    items = {i: interaction(i) for i in ids}
    pick = st.selectbox("Scenario", ids, format_func=lambda i: items[i]["title"], key="ag_pick")
    show(items[pick], "ask")

elif choice == "approval":
    flow = ["propose", "self-approve", "approve", "approve-again"]
    labels = ["1 Propose", "2 Proposer tries to approve", "3 Second person approves", "4 Same approval replayed"]
    st.write("Follow one write-off through its life. The ledger changes at step 3 only, and only once.")
    step = st.radio("Step", range(4), format_func=lambda i: labels[i], horizontal=True, key="ag_flow")
    show(interaction(flow[step]), "flow")
    done = sum(interaction(f)["new_postings"] for f in flow[: step + 1])
    st.progress(min(done, 1), text=f"Ledger postings so far: {done}")

elif choice == "adaptive":
    trace = recording("adaptive_conversation")
    st.caption("Recorded offline simulation with synthetic finance records.")
    turns = trace["turns"]
    current = st.selectbox("Conversation step", range(len(turns)),
                           format_func=lambda i: turns[i]["label"], key="adaptive_replay")
    turn = turns[current]
    st.write(f"**Status** {turn['status']}")
    if turn["sources"]:
        st.write("**Sources** " + ", ".join(turn["sources"]))
    if turn.get("adjustment"):
        st.json(turn["adjustment"])
    if turn.get("readback"):
        st.success("Verified ledger readback")
    st.metric("Ledger postings", turn["ledger_postings"])

elif choice == "engineering":
    engineering = recording("engineering_aidlc")
    st.caption("Recorded offline simulation in a disposable repository. The hosted view only replays the evidence.")
    steps = engineering["steps"]
    position = st.selectbox("Engineering step", range(len(steps)),
                            format_func=lambda index: steps[index]["label"], key="engineering_replay")
    evidence = steps[position]
    st.write(f"**Execution mode** {evidence['mode']}")
    if evidence.get("capability_id"):
        st.write(f"**Logical capability** {evidence['capability_id']} v{evidence['capability_version']}")
    if "model_calls" in evidence:
        st.metric("Model calls", evidence["model_calls"])
    if "checks" in evidence:
        st.metric("Verification checks passed", evidence["checks"])
    if "current_fee" in evidence:
        st.metric("Synthetic fixed fee", evidence["current_fee"])
    if evidence.get("corrections"):
        st.info("The first edit failed its acceptance test. The workflow restored it and verified a corrected edit.")
    if evidence.get("stale_context_rejected"):
        st.info("The reviewed specification changed the commit. Investigation now requires a fresh snapshot.")
    if evidence.get("committed"):
        st.success("A fresh session recovered the committed verification record.")
    if evidence.get("verified"):
        st.success("The answer passed its offline evidence check.")
    if "conversation_version" in evidence:
        st.write(f"Conversation version {evidence['conversation_version']} after refreshing repository evidence.")
    if "draft_version" in evidence:
        st.write(f"Draft version {evidence['draft_version']}. The committed specification has not changed.")
