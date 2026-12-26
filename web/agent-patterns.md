---
title: "Agent patterns: MCP, RAG, A2A"
description: Thirteen implementation steps, from MCP tool discovery to a hosted A2A specialist, each with its evidence.
hide: [toc]
---

# Agent patterns: MCP, RAG, A2A

{{ badge: explore }}

Interactive architecture tour · synthetic examples · no live inference on this page

Follow one finance investigation through agent-owned goals, MCP tool discovery, API execution, policy retrieval, evidence validation and a guarded decision. Choose a step to inspect its responsibility, failure handling and implementation.

## Explore the thirteen steps

{{ pattern_steps }}

## Start here by role

{{ pattern_roles }}

## Reuse → extend → build

- **Reuse.** E2A governance, provider adapters, MCP tool service and existing orchestration.
- **Extend.** Tenant-safe routing, discovery policy, evidence contracts and bounded agent steps.
- **Build.** Finance-specific specialist, synthetic policies and verification scenarios.

## Verification and limitations

Evidence: the e2a-managed-providers concrete-agent-evidence and main CI workflows passed at merge commit bdba48cc (PR #96). This includes local SDK interoperability, signed-JWT authentication tests, governed capabilities on E2A, the 81-case offline eval gate and the Cloud Run image build. The Cloud Run specialist was deployed once by the owner on 2026-12-21: five of five smoke steps passed against the service and it was torn down after about 12 minutes (redacted evidence in e2a-managed-providers). A live Gemini API free-tier run was recorded on 2026-12-21 and CI replays the recording. No live managed gateway or operated A2A runtime is claimed.

The hosted page is an interactive **explanation of implementation**, not a replay of recorded executions or a live agent session.

Read the [concrete agents design](https://github.com/subhamviky/e2a-managed-providers/blob/main/docs/design/CONCRETE_AGENTS_DESIGN.md) and run the examples and tests locally from the [concrete-agent guide](https://github.com/subhamviky/e2a-managed-providers/tree/main/examples/concrete_agents). Official A2A SDK loopback interoperability passed in CI. Deployed managed MCP, a provisioned Bedrock Knowledge Base, live Claude inference, durable A2A task state and deployed identity validation remain separate evidence gates.
