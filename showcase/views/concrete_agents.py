"""Read-only interactive tour of concrete agent implementation evidence.

No remote calls, provider keys, synthetic model claims or duplicated business logic.
"""
import streamlit as st

st.title("Concrete agent engineering")
st.caption("Interactive architecture tour · synthetic examples · no live inference on this page")
st.write(
    "Follow one finance investigation through agent-owned goals, MCP tool discovery, "
    "API execution, policy retrieval, evidence validation and a guarded decision. "
    "Choose a step to inspect its responsibility, failure handling and implementation."
)

BASE = "https://github.com/subhamviky/e2a-managed-providers/blob/main/"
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
st.info("Evidence: the e2a-managed-providers concrete-agent-evidence and main CI workflows passed at merge commit 763595ae (PR #82). This includes local SDK interoperability, signed-JWT authentication tests, and E2A capability-registry integration with offline specialist/MCP/direct alternatives. No live managed gateway or deployed A2A runtime is claimed.")
st.info("The hosted page is an interactive **explanation of implementation**, not a replay of recorded executions or a live agent session.")
st.markdown(
    "Run the examples and tests locally from the "
    "[concrete-agent guide](https://github.com/subhamviky/e2a-managed-providers/tree/main/examples/concrete_agents). "
    "Official A2A SDK loopback interoperability passed in CI. Deployed managed MCP, a provisioned "
    "Bedrock Knowledge Base, live Claude inference, durable A2A task state and deployed identity "
    "validation remain separate evidence gates."
)
