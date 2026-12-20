# Enterprise Agentic AI portfolio — architecture and reading guide

> **Scope and evidence:** This is a navigation and design overview, not a claim of live deployment. Individual repositories own their detailed designs, tests, and runtime evidence. The hosted showcase is read-only replay/explanation.

## Start here: choose a reading path

| Reader | Recommended path |
| --- | --- |
| Recruiter / hiring manager (5 minutes) | [Showcase overview](../../README.md) → [hosted read-only tour](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/) → [finance scenario](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/agentic-ai-scenarios?tab=adaptive) |
| Architect (20 minutes) | This guide → [E2A architecture](https://github.com/subhamviky/e2a-framework) → [capability contracts](https://github.com/subhamviky/e2a-framework/blob/main/docs/capability-declarations.md) → [Finance Assistant design](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/design/GENAI_ASSISTANT_DESIGN.md) |
| Engineer (hands-on) | [E2A capability integration examples](https://github.com/subhamviky/e2a-managed-providers/tree/main/examples/concrete_agents) → [Finance capability implementation](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/genai-assistant-service/src/genai_assistant_service/services/exception_capability.py) → [managed MCP integration test](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/genai-assistant-service/tests/test_managed_mcp_capability.py) |
| Production engineering / reliability | [O2C design](https://github.com/subhamviky/order-to-cash-agentic-ai/blob/main/docs/design/O2C_DESIGN.md) → [Reconciliation design](https://github.com/subhamviky/payment-reconciliation-engine/blob/main/docs/design/RECONCILIATION_DESIGN.md) → [Settlement design](https://github.com/subhamviky/financial-settlement-platform/blob/main/docs/design/SETTLEMENT_PLATFORM_DESIGN.md) |

## Architecture at a glance

```text
                 Enterprise Finance GenAI Assistant
                 intent → evidence → reasoning → proposal
                         |                  |
                  governed reads     approval checkpoint
                         |                  |
          +--------------+------------------+----------------+
          |              |                  |                |
      Order-to-Cash   Reconciliation   Settlement Ledger   AI Audit
      order workflow  bank lines and   confirmed writes    event risk
                      exceptions       and read-back       and policy RAG
          +--------------+------------------+----------------+
                         |
          E2A runtime contracts and adapters
       governance / identity / state / idempotency /
       typed tools / agent workflows / observability
                         |
         Optional E2A orchestration and managed providers
          adaptive reads / specialist / MCP gateway
                         |
              A2C build-time scaffolding
```

**Separation of responsibilities:** E2A supplies reusable runtime primitives; A2C supports build-time scaffolding. Consuming services own business rules, source-of-truth state and authorization. The LLM may classify, investigate or explain; financial posting remains governed by deterministic checks, approval and idempotent execution.

## Source-of-truth documentation

| Component | Overview | Detailed design / evidence |
| --- | --- | --- |
| E2A framework | [README](https://github.com/subhamviky/e2a-framework) | [Architecture journey](https://github.com/subhamviky/e2a-framework/tree/main/docs/architecture-journey), [capability declarations](https://github.com/subhamviky/e2a-framework/blob/main/docs/capability-declarations.md) |
| Managed provider adapters | [README](https://github.com/subhamviky/e2a-managed-providers) | [Design index](https://github.com/subhamviky/e2a-managed-providers/tree/main/docs/design), [concrete agent evidence](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENT_ENGINEERING.md) |
| Adaptive orchestration | [README](https://github.com/subhamviky/e2a-orchestration) | [Tests and source](https://github.com/subhamviky/e2a-orchestration/tree/main/tests) |
| A2C | [README](https://github.com/subhamviky/a2c-framework) | [Framework reference](https://github.com/subhamviky/a2c-framework/blob/main/docs/A2C_FRAMEWORK_REFERENCE.md) |
| Finance GenAI Assistant | [README](https://github.com/subhamviky/enterprise-finance-genai-assistant) | [Design (Markdown)](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/design/GENAI_ASSISTANT_DESIGN.md), [Design (PDF)](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/design/GenAI_Assistant_Design_Document.pdf), [Runbook](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/RUNBOOK.md) |
| Order-to-Cash | [README](https://github.com/subhamviky/order-to-cash-agentic-ai) | [Design](https://github.com/subhamviky/order-to-cash-agentic-ai/blob/main/docs/design/O2C_DESIGN.md), [PDF](https://github.com/subhamviky/order-to-cash-agentic-ai/blob/main/docs/design/O2C_Design_Document.pdf) |
| Payment Reconciliation | [README](https://github.com/subhamviky/payment-reconciliation-engine) | [Design](https://github.com/subhamviky/payment-reconciliation-engine/blob/main/docs/design/RECONCILIATION_DESIGN.md) |
| Financial Settlement & AI Audit | [README](https://github.com/subhamviky/financial-settlement-platform) | [Design](https://github.com/subhamviky/financial-settlement-platform/blob/main/docs/design/SETTLEMENT_PLATFORM_DESIGN.md) |
| Showcase | [README](https://github.com/subhamviky/enterprise-agentic-showcase) | [Recorded scenarios](https://github.com/subhamviky/enterprise-agentic-showcase/tree/main/data/recordings) |

## Recent capability integration — what is actually proven

- Finance Assistant's optional adaptive path binds a versioned reconciliation-exception capability to a local specialist or direct read through E2A's registry and governed read interface.
- [Managed MCP test](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/genai-assistant-service/tests/test_managed_mcp_capability.py) exercises the actual `BearerGatewayTool` adapter against an HTTP mock, verifying tool-call shape, tenant propagation, authentication, typed projection and denial.
- [Adaptive CI](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/.github/workflows/genai-assistant-service-ci.yml) installs the optional managed/orchestration dependencies and explicitly requires both managed MCP tests to pass.
- **Not proven by those tests:** an externally deployed managed MCP gateway, live provider credentials, production throughput or enterprise operating history. Other finance consumers use E2A primitives but do not all require dynamic capability selection.

## How to interpret the design

1. Follow an order from intake to settlement and bank reconciliation; distinguish ledger state from AI explanation.
2. Follow an investigation from tenant-scoped evidence to a proposal; inspect the separate approval/resume boundary.
3. Compare a fixed workflow with an adaptive read-only conversation. Adaptivity is bounded by granted tools, budgets and deterministic validation.
4. Treat recorded cloud runs, simulated stand-ins, mocked MCP HTTP, and deployed production operations as **different evidence classes**.
5. Check the owning repository's current code, tests and CI before claiming a particular runtime capability is active.

**Maintenance rule:** Update this index when the owning repository changes its public contract or evidence. Keep historical PDFs and recordings labeled with their snapshot date rather than silently presenting them as synchronized with every later commit.
