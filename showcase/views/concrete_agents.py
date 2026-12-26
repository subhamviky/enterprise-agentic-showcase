"""Read-only interactive tour of concrete agent implementation evidence.

No remote calls, provider keys, synthetic model claims or duplicated business logic.
"""
import streamlit as st

from showcase.agent_patterns import BASE, DESIGN, STEPS

st.title("Agent patterns: MCP, RAG, A2A")
st.caption("Interactive architecture tour · synthetic examples · no live inference on this page")
st.write(
    "Follow one finance investigation through agent-owned goals, MCP tool discovery, "
    "API execution, policy retrieval, evidence validation and a guarded decision. "
    "Choose a step to inspect its responsibility, failure handling and implementation."
)

st.subheader("Start here by role")
r1, r2, r3 = st.columns(3)
with r1, st.container(border=True):
    st.markdown("**Applied AI architect / specialist solutions architect**")
    st.write("Business case and requirements, then the trust boundaries, data contracts and the deterministic approval "
             "boundary between the agent and the system of record.")
    st.link_button("Business case and use cases", DESIGN + "#1-business-case-and-motivation")
with r2, st.container(border=True):
    st.markdown("**Forward deployed engineer / applied AI engineer**")
    st.write("Use cases and acceptance criteria, then the evals, threat model, evidence ledger and the recorded live "
             "and Cloud Run runs.")
    st.link_button("Use cases and acceptance criteria", DESIGN + "#2-use-cases-and-acceptance-criteria")
with r3, st.container(border=True):
    st.markdown("**Agentic AI platform architect**")
    st.write("Ownership split, implementation map on E2A, decisions and the deployment kit; for charges, settlement and "
             "payment platforms, data contracts, task lifecycle and failures.")
    st.link_button("Ownership and implementation map", DESIGN + "#4-high-level-design-and-ownership")
choice = st.selectbox("Explore an implementation step", list(range(len(STEPS))),
                      format_func=lambda i: STEPS[i]["title"])
step = STEPS[choice]
with st.container(border=True):
    st.subheader(step["title"])
    st.markdown("**Responsibility:** " + step["owner"])
    st.write(step["purpose"])
    st.markdown("**What happens**")
    for action in step["actions"]:
        st.write("• " + action)
    st.markdown("**Failure boundary:** " + step["failure"])
    st.caption("Evidence: " + step["evidence"])
    st.link_button("Inspect implementation on GitHub", BASE + step["path"])

st.subheader("Reuse → extend → build")
a, b, c = st.columns(3)
with a, st.container(border=True):
    st.markdown("**Reuse**")
    st.write("E2A governance, provider adapters, MCP tool service and existing orchestration.")
with b, st.container(border=True):
    st.markdown("**Extend**")
    st.write("Tenant-safe routing, discovery policy, evidence contracts and bounded agent steps.")
with c, st.container(border=True):
    st.markdown("**Build**")
    st.write("Finance-specific specialist, synthetic policies and verification scenarios.")

st.subheader("Verification and limitations")
st.info("Evidence: the e2a-managed-providers concrete-agent-evidence and main CI workflows passed at merge commit bdba48cc (PR #96). This includes local SDK interoperability, signed-JWT authentication tests, governed capabilities on E2A, the 81-case offline eval gate and the Cloud Run image build. The Cloud Run specialist was deployed once by the owner on 2026-12-21: five of five smoke steps passed against the service and it was torn down after about 12 minutes (redacted evidence in e2a-managed-providers). A live Gemini API free-tier run was recorded on 2026-12-21 and CI replays the recording. No live managed gateway or operated A2A runtime is claimed.")
st.info("The hosted page is an interactive **explanation of implementation**, not a replay of recorded executions or a live agent session.")
st.markdown(
    "Read the [concrete agents design](" + DESIGN + ") and run the examples and tests locally from the "
    "[concrete-agent guide](https://github.com/subhamviky/e2a-managed-providers/tree/main/examples/concrete_agents). "
    "Official A2A SDK loopback interoperability passed in CI. Deployed managed MCP, a provisioned "
    "Bedrock Knowledge Base, live Claude inference, durable A2A task state and deployed identity "
    "validation remain separate evidence gates."
)
