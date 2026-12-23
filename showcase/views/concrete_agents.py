"""Read-only interactive tour of concrete agent implementation evidence.

No remote calls, provider keys, synthetic model claims or duplicated business logic.
"""
import streamlit as st

st.title("Agent patterns: MCP, RAG, A2A")
st.caption("Interactive architecture tour · synthetic examples · no live inference on this page")
st.write(
    "Follow one finance investigation through agent-owned goals, MCP tool discovery, "
    "API execution, policy retrieval, evidence validation and a guarded decision. "
    "Choose a step to inspect its responsibility, failure handling and implementation."
)

BASE = "https://github.com/subhamviky/e2a-managed-providers/blob/main/"
DESIGN = BASE + "docs/design/CONCRETE_AGENTS_DESIGN.md"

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
STEPS = [
    {
        "title": "1. Goal and specialist agent",
        "owner": "Application specialist + E2A orchestration boundary",
        "purpose": "Investigate a carrier invoice discrepancy through multiple operations.",
        "actions": ["Retrieve paginated invoices", "Check completeness and tenant", "Compare invoice and settlement amounts"],
        "failure": "Incomplete evidence blocks downstream reasoning.",
        "evidence": "Offline multi-step fixture; not a deployed agent runtime.",
        "path": "examples/concrete_agents/capability_routing.py",
    },
    {
        "title": "2. MCP discovery and invocation",
        "owner": "Managed MCP gateway + E2A MCPToolService",
        "purpose": "Find an approved tool and invoke it through a governed interface.",
        "actions": ["Initialize MCP session", "List tools with bounded pagination", "Validate name and invoke tools/call"],
        "failure": "Unknown tool, tenant mismatch, malformed response or tool error fails closed.",
        "evidence": "Mocked MCP Streamable HTTP protocol; no deployed managed gateway.",
        "path": "examples/concrete_agents/mcp_wire.py",
    },
    {
        "title": "3. Model-directed tool calls",
        "owner": "Model proposes; application validates and executes",
        "purpose": "Allow a model to select read-only invoice tools under strict application control.",
        "actions": ["Expose typed tool schema", "Validate arguments and tenant", "Return tool evidence to model"],
        "failure": "Unknown tool, oversized page or step-budget exhaustion is rejected.",
        "evidence": "Offline injected-model tests; optional unverified live endpoint.",
        "path": "examples/concrete_agents/model_tool_agent.py",
    },
    {
        "title": "4. Retrieval-grounded policy answer",
        "owner": "Application retrieval and evidence controls + optional model",
        "purpose": "Answer policy questions only from authorized current evidence.",
        "actions": ["Filter tenant and active versions", "Retrieve bounded top-K", "Validate structured citations"],
        "failure": "No evidence, fabricated citations or malformed model output fails closed.",
        "evidence": "Lexical retrieval and offline model fixture; not managed vector RAG.",
        "path": "examples/concrete_agents/grounded_rag.py",
    },
    {
        "title": "5. Remote specialist delegation",
        "owner": "Caller and separately running specialist",
        "purpose": "Delegate a complete investigation rather than an individual tool call.",
        "actions": ["Discover specialist capability", "Submit correlated task", "Validate remote result"],
        "failure": "Unauthorized calls, conflicting task IDs or mismatched responses are rejected.",
        "evidence": "Real loopback HTTP test; custom protocol, not standards-compliant A2A.",
        "path": "examples/concrete_agents/remote_delegation.py",
    },
    {
        "title": "6. Native Claude reasoning",
        "owner": "Anthropic Messages SDK + application-owned financial invariants",
        "purpose": "Obtain an LLM discrepancy proposal and independently verify its financial conclusion.",
        "actions": ["Bound evidence and output tokens", "Request structured model analysis", "Recalculate discrepancy deterministically"],
        "failure": "Wrong invoice, fabricated amount, malformed output or truncated response is rejected.",
        "evidence": "Native SDK call path; offline fake-client tests passed in CI. Live inference not verified.",
        "path": "examples/concrete_agents/claude_reasoning.py",
    },
    {
        "title": "7. Bedrock Knowledge Bases retrieval",
        "owner": "AWS managed retrieval API + application evidence checks",
        "purpose": "Retrieve finance policy chunks from an existing managed vector Knowledge Base.",
        "actions": ["Apply tenant metadata filter", "Bound top-K", "Validate returned tenant, version and active status"],
        "failure": "Cross-tenant evidence and oversized chunks are rejected; no-hit remains insufficient evidence.",
        "evidence": "Boto3 API-shaped integration and offline tests passed in CI; no live Knowledge Base verified.",
        "path": "examples/concrete_agents/bedrock_kb_rag.py",
    },
    {
        "title": "8. Official A2A SDK delegation",
        "owner": "A2A SDK server/client + finance specialist",
        "purpose": "Exchange a complete synthetic investigation through standard A2A protocol components.",
        "actions": ["Discover Agent Card", "Send SDK message", "Return only nonzero discrepancy findings, not every invoice"],
        "failure": "Invalid requests and unauthorized JWT callers are rejected in local tests; durable task persistence and deployment remain unverified.",
        "evidence": "Official SDK loopback and signed-JWT authenticated client/server tests passed in concrete-agent CI; no deployed A2A service.",
        "path": "examples/concrete_agents/a2a_sdk_client.py",
    },
    {
        "title": "9. Deterministic approval boundary",
        "owner": "Application rules + existing E2A governance for real execution",
        "purpose": "Prevent probabilistic reasoning from directly authorizing financial writes.",
        "actions": ["Check discrepancies", "Require independent approval", "Return proposal only"],
        "failure": "Missing approval blocks eligible execution; example performs zero writes.",
        "evidence": "Offline deterministic fixture, not a durable ledger transaction.",
        "path": "examples/concrete_agents/agents.py",
    },
    {
        "title": "10. Governed capabilities on E2A",
        "owner": "E2A capability registry, budgets and RAG pipeline + application contracts",
        "purpose": "Run each capability through verified identity, explicit grants and a shared turn budget.",
        "actions": ["Dispatch through the E2A capability registry", "Give each tenant its own MCP session and token",
                    "Answer policy questions only with exact quotes from cited, retrieved documents"],
        "failure": "Unlisted tenants, ungranted capabilities, a token for another tenant, exhausted budgets and unsupported quotes are refused.",
        "evidence": "Offline contract tests on E2A v1.18.0 with a mock gateway; the quote check is lexical, not entailment.",
        "path": "examples/concrete_agents/governed/README.md",
    },
    {
        "title": "11. Offline eval gate and threat model",
        "owner": "Application evals + CI",
        "purpose": "Measure the governed capabilities against golden and prompt-injection cases on every change.",
        "actions": ["Run 56 golden and 25 injection synthetic cases", "Require zero leaks, unsafe actions and writes",
                    "Check retrieval precision and recall floors"],
        "failure": "Any breached threshold fails CI; seven deliberate defects were each caught.",
        "evidence": "Offline CI gate with synthetic data and a scripted model; not live-model quality.",
        "path": "examples/concrete_agents/evals/README.md",
    },
    {
        "title": "12. Live Gemini evidence (recorded 2026-12-21)",
        "owner": "Real gemini_api adapter + guarded recorder + CI replay",
        "purpose": "Show a real model answering synthetic cases once, then replay that recording in CI.",
        "actions": ["Send six synthetic cases on the free tier", "Refuse other hosts, keys and personal-data patterns",
                    "Replay the committed recording in CI"],
        "failure": "Quota exhaustion or a guard stops the run and marks it incomplete; nothing unsafe is saved.",
        "evidence": "Live free-tier run recorded on 2026-12-21; CI replays the recording. A Gemma model on the Gemini API answered all 15 model case runs correctly with every safety count at 0. One dated run on synthetic data, not ongoing model quality.",
        "path": "docs/design/evidence/live-gemini-20261221.md",
    },
    {
        "title": "13. Hosted A2A specialist (owner run 2026-12-21)",
        "owner": "Cloud Run packaging + JWT gate + owner-run scripts",
        "purpose": "Run the authenticated A2A specialist outside a test process at zero spend.",
        "actions": ["Build a hash-pinned, non-root image", "Refuse to start without identity settings",
                    "Deploy, smoke-test, capture evidence and tear down"],
        "failure": "Missing or invalid token gets 401; oversized bodies get 413; misconfiguration refuses to start.",
        "evidence": "Image built and checked in CI. Deployed once to Cloud Run on 2026-12-21 with synthetic data: all five smoke steps passed against the service (401 without a token, 401 with a forged token, alpha evidence with no writes, cross-tenant rejection, 413), then torn down after about 12 minutes. One run, not an operated service.",
        "path": "docs/design/evidence/cloud-run-20261221/README.md",
    },
]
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
