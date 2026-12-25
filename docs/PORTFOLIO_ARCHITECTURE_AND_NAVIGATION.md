# Enterprise Agentic AI portfolio — architecture and reading guide

> **Scope and evidence:** This is a navigation and design overview, not a claim of live deployment. Individual repositories own their detailed designs, tests, and runtime evidence. The hosted showcase is read-only replay/explanation.

## Start here: choose a reading path

**By target role.** Three roles: applied AI architect or specialist solutions architect, forward deployed or applied AI engineer, and agentic AI platform architect, which also covers charges, settlement and payment platforms. AI-assisted SDLC, developer transformation and developer acceleration sit within the solutions architect and platform paths. All three paths start from the same professional foundation: long-term ownership of a shared charge-calculation platform, customer advisory and technical leadership ([profile](https://github.com/subhamviky/subhamviky#professional-foundation)). They then follow different evidence.

| Target role | Path |
| --- | --- |
| Applied AI architect, specialist solutions architect | [Managed provider designs](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/README.md) → [models × clouds matrix](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/matrix/MODEL_CLOUD_MATRIX.md) → [agentic platform map](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/platforms/AGENTIC_PLATFORM_MAP.md) → [finance case study: composing managed services](https://github.com/subhamviky/e2a-framework/blob/main/docs/architecture-journey/05-managed-service-composition-case-study.md) → [CQRS cloud landing zone](https://github.com/subhamviky/e2a-framework/blob/main/docs/CQRS_CLOUD_LANDING_ZONE.md) → [Finance Assistant solution overview](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/engineering/product/solution-overview.md) → [API request builder](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/api-builder) |
| Forward deployed engineer, applied AI engineer | [Concrete agents: business case and use cases](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENTS_DESIGN.md) → [agent patterns tour](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/agent-patterns) → [Finance GenAI Assistant](https://github.com/subhamviky/enterprise-finance-genai-assistant) and its [solution overview](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/engineering/product/solution-overview.md) → [assistant evaluation report](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/EVALUATION_REPORT.md) → [concrete agent evals](https://github.com/subhamviky/e2a-managed-providers/blob/main/examples/concrete_agents/evals/README.md) and [evidence ledger](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENT_EVIDENCE_LEDGER.md) → [live Gemini run](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/evidence/live-gemini-20261221.md) → [Cloud Run deployment](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CLOUD_RUN_DEPLOYMENT.md) |
| Agentic AI platform architect | [E2A](https://github.com/subhamviky/e2a-framework) → [family system design](https://github.com/subhamviky/e2a-framework/blob/main/docs/design/system/E2A_FAMILY_SYSTEM_DESIGN.md) → [managed provider bindings](https://github.com/subhamviky/e2a-managed-providers) → [concrete agents on E2A](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENTS_DESIGN.md#4-high-level-design-and-ownership) → [A2C](https://github.com/subhamviky/a2c-framework) → [Agent Framework Studio](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/framework-studio) → [architecture journey](https://github.com/subhamviky/e2a-framework/tree/main/docs/architecture-journey) |
| Charges, settlement and payment platforms | [Settlement design (ledger, outbox, saga)](https://github.com/subhamviky/financial-settlement-platform/blob/main/docs/design/SETTLEMENT_PLATFORM_DESIGN.md) → [Reconciliation design](https://github.com/subhamviky/payment-reconciliation-engine/blob/main/docs/design/RECONCILIATION_DESIGN.md) → [O2C design](https://github.com/subhamviky/order-to-cash-agentic-ai/blob/main/docs/design/O2C_DESIGN.md) → [Settlement specs](https://github.com/subhamviky/financial-settlement-platform/blob/main/specs/README.md) → [payments and reconciliation replay](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/payments-reconciliation) → [E2A deterministic CQRS](https://github.com/subhamviky/e2a-framework/blob/main/docs/design/cqrs/E2A_CQRS_DESIGN.md) |

**AI-assisted SDLC (AI-DLC), developer transformation and developer acceleration.** Part of the applied AI / solutions architect path and the agentic AI platform path, not a separate role. Applied AI: [Engineering AI-DLC replay](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/finance-assistant?tab=engineering) → [conversational AI-DLC evaluation](https://github.com/subhamviky/a2c-framework/blob/main/docs/CONVERSATIONAL_AIDLC_EVALUATION.md). Platform: [E2A AI-DLC design](https://github.com/subhamviky/e2a-framework/blob/main/docs/design/aidlc/E2A_AIDLC_DESIGN.md) → [A2C (P0, G2C, A2C)](https://github.com/subhamviky/a2c-framework) → [what building the finance services changed in A2C](https://github.com/subhamviky/a2c-framework#used-to-build-the-finance-portfolio-and-what-each-build-changed). The pipeline generated each finance service's scaffold (structure, contracts, Terraform, CI, release gate); the domain logic was completed on those contracts, and each build fed fixes back into the frameworks. After the build, A2C generates standing context for managed coding agents (`AGENTS.md`, `CLAUDE.md`, Copilot instructions) and an `aidlc-verify` gate that checks every pull request, whoever wrote it ([A2C v1.10.0](https://github.com/subhamviky/a2c-framework/releases/tag/v1.10.0)); all five finance services now run it. These are independent projects on synthetic data, not team or production adoption.

**By time and depth.**

| Reader | Recommended path |
| --- | --- |
| Recruiter / hiring manager (5 minutes) | [Showcase overview](../README.md) → [hosted read-only tour](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/) → [finance scenario](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/finance-assistant?tab=adaptive) → [agent patterns tour](https://enterprise-agentic-showcase-cvbpnzmp8t3d5r8s8eoz7j.streamlit.app/agent-patterns) |
| Architect (20 minutes) | This guide → [E2A architecture](https://github.com/subhamviky/e2a-framework) → [capability contracts](https://github.com/subhamviky/e2a-framework/blob/main/docs/capability-declarations.md) → [Finance Assistant design](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/design/GENAI_ASSISTANT_DESIGN.md) → [Concrete agents design](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENTS_DESIGN.md) |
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

**How to use the frameworks:** the [Enterprise-to-Agentic (E2A) Framework Documentation](https://subhamviky.github.io/e2a-docs/) has quickstarts, guides and the API reference.

**Every design document in one table, Markdown and PDF to view or download:** [design document index](https://github.com/subhamviky/subhamviky/blob/main/DESIGN_DOCUMENTS.md).

For each framework, "Challenges handled" opens a table of the distributed-system and AI-specific challenges it handles, each with the class or method and the test behind it.

| Component | Overview | Detailed design / evidence |
| --- | --- | --- |
| E2A framework | [Documentation](https://subhamviky.github.io/e2a-docs/core/) · [README](https://github.com/subhamviky/e2a-framework) · [Challenges handled](https://github.com/subhamviky/e2a-framework#challenges-handled-at-a-glance) | [Design index: core, CQRS, AI-DLC, family and consumers](https://github.com/subhamviky/e2a-framework/blob/main/docs/design/README.md), [Architecture journey](https://github.com/subhamviky/e2a-framework/tree/main/docs/architecture-journey), [capability declarations](https://github.com/subhamviky/e2a-framework/blob/main/docs/capability-declarations.md) |
| Managed provider adapters | [Documentation](https://subhamviky.github.io/e2a-docs/providers/) · [README](https://github.com/subhamviky/e2a-managed-providers) · [Challenges handled](https://github.com/subhamviky/e2a-managed-providers#challenges-handled-at-a-glance) | [Design index](https://github.com/subhamviky/e2a-managed-providers/tree/main/docs/design), [concrete agents design](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENTS_DESIGN.md) ([PDF](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENTS_DESIGN.pdf)), [evidence ledger](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENT_EVIDENCE_LEDGER.md), [threat model](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENT_THREAT_MODEL.md) |
| Adaptive orchestration | [Documentation](https://subhamviky.github.io/e2a-docs/orchestration/) · [README](https://github.com/subhamviky/e2a-orchestration) · [Challenges handled](https://github.com/subhamviky/e2a-orchestration#challenges-handled-at-a-glance) | [Design (Markdown)](https://github.com/subhamviky/e2a-orchestration/blob/main/docs/design/E2A_ORCHESTRATION_DESIGN.md), [Design (PDF)](https://github.com/subhamviky/e2a-orchestration/blob/main/docs/design/E2A_Orchestration_Design.pdf), [tests](https://github.com/subhamviky/e2a-orchestration/tree/main/tests) |
| A2C | [Documentation](https://subhamviky.github.io/e2a-docs/build/) · [README](https://github.com/subhamviky/a2c-framework) · [Challenges handled](https://github.com/subhamviky/a2c-framework#challenges-handled-at-a-glance) | Design: [A2C](https://github.com/subhamviky/a2c-framework/blob/main/docs/design/a2c/A2C_FRAMEWORK_DESIGN.md) ([PDF](https://github.com/subhamviky/a2c-framework/blob/main/docs/design/a2c/A2C_Framework_Design_Document.pdf)), [P0](https://github.com/subhamviky/a2c-framework/blob/main/docs/design/p0/P0_FRAMEWORK_DESIGN.md) ([PDF](https://github.com/subhamviky/a2c-framework/blob/main/docs/design/p0/P0_Framework_Design_Document.pdf)), [G2C](https://github.com/subhamviky/a2c-framework/blob/main/docs/design/g2c/G2C_FRAMEWORK_DESIGN.md) ([PDF](https://github.com/subhamviky/a2c-framework/blob/main/docs/design/g2c/G2C_Framework_Design_Document.pdf)); [framework reference](https://github.com/subhamviky/a2c-framework/blob/main/docs/A2C_FRAMEWORK_REFERENCE.md) |
| Finance GenAI Assistant | [README](https://github.com/subhamviky/enterprise-finance-genai-assistant) | [Design (Markdown)](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/design/GENAI_ASSISTANT_DESIGN.md), [Design (PDF)](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/design/GenAI_Assistant_Design_Document.pdf), [Runbook](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/docs/RUNBOOK.md) |
| Order-to-Cash | [README](https://github.com/subhamviky/order-to-cash-agentic-ai) | [Design](https://github.com/subhamviky/order-to-cash-agentic-ai/blob/main/docs/design/O2C_DESIGN.md), [PDF](https://github.com/subhamviky/order-to-cash-agentic-ai/blob/main/docs/design/O2C_Design_Document.pdf) |
| Payment Reconciliation | [README](https://github.com/subhamviky/payment-reconciliation-engine) | [Design](https://github.com/subhamviky/payment-reconciliation-engine/blob/main/docs/design/RECONCILIATION_DESIGN.md), [PDF](https://github.com/subhamviky/payment-reconciliation-engine/blob/main/docs/design/Reconciliation_Design_Document.pdf) |
| Financial Settlement & AI Audit | [README](https://github.com/subhamviky/financial-settlement-platform) | [Design](https://github.com/subhamviky/financial-settlement-platform/blob/main/docs/design/SETTLEMENT_PLATFORM_DESIGN.md), [PDF](https://github.com/subhamviky/financial-settlement-platform/blob/main/docs/design/Settlement_Platform_Design_Document.pdf) |
| Capability-oriented DSA | [README](https://github.com/subhamviky/capability-oriented-dsa) | [Architecture](https://github.com/subhamviky/capability-oriented-dsa/blob/main/docs/architecture.md) |
| Showcase | [README](https://github.com/subhamviky/enterprise-agentic-showcase) | [Recorded scenarios](https://github.com/subhamviky/enterprise-agentic-showcase/tree/main/data/recordings) |

## Recent capability integration — what is actually proven

- Finance Assistant's optional adaptive path binds a versioned reconciliation-exception capability to a local specialist or direct read through E2A's registry and governed read interface.
- [Managed MCP test](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/genai-assistant-service/tests/test_managed_mcp_capability.py) exercises the actual `BearerGatewayTool` adapter against an HTTP mock, verifying tool-call shape, tenant propagation, authentication, typed projection and denial.
- [Adaptive CI](https://github.com/subhamviky/enterprise-finance-genai-assistant/blob/main/.github/workflows/genai-assistant-service-ci.yml) installs the optional managed/orchestration dependencies and explicitly requires both managed MCP tests to pass.
- The [concrete agents](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENTS_DESIGN.md) run governed capabilities through E2A's capability registry, with one MCP session per tenant and quote-span grounded answers. An 81-case offline eval gate (golden and prompt-injection) runs in CI.
- The authenticated A2A specialist was deployed once to Cloud Run by the owner on 2026-12-21: five of five smoke steps passed against the service, then it was torn down ([redacted evidence](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/evidence/cloud-run-20261221/README.md)). A live Gemini API free-tier run was recorded on 2026-12-21 and CI replays the recording ([report](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/evidence/live-gemini-20261221.md)).
- The AI-DLC pipeline scaffolded the finance services; each untouched scaffold is kept on an `aidlc/*` branch, and A2C's changelog names the fixes those builds caused ([table](https://github.com/subhamviky/a2c-framework#used-to-build-the-finance-portfolio-and-what-each-build-changed)).
- The `aidlc-verify` change gate was trialled on the reconciliation engine on 2026-12-21 (synthetic data, CI): one pull request held for a maintainer's label ([#39](https://github.com/subhamviky/payment-reconciliation-engine/pull/39)), one passed ([#40](https://github.com/subhamviky/payment-reconciliation-engine/pull/40)), one failed because it added a dependency ([#41](https://github.com/subhamviky/payment-reconciliation-engine/pull/41)). It proves the gate's rules on one repository, not the quality of any coding agent's changes. The gate was then rolled out to the other finance services, pinned to A2C v1.10.0.
- **Not proven by those tests:** an externally deployed managed MCP gateway, live provider credentials, production throughput or enterprise operating history. Other finance consumers use E2A primitives but do not all require dynamic capability selection.

## How to interpret the design

1. Follow an order from intake to settlement and bank reconciliation; distinguish ledger state from AI explanation.
2. Follow an investigation from tenant-scoped evidence to a proposal; inspect the separate approval/resume boundary.
3. Compare a fixed workflow with an adaptive read-only conversation. Adaptivity is bounded by granted tools, budgets and deterministic validation.
4. Treat recorded cloud runs, simulated stand-ins, mocked MCP HTTP, and deployed production operations as **different evidence classes**.
5. Check the owning repository's current code, tests and CI before claiming a particular runtime capability is active.

**Maintenance rule:** Update this index when the owning repository changes its public contract or evidence. Keep historical PDFs and recordings labeled with their snapshot date rather than silently presenting them as synchronized with every later commit.
