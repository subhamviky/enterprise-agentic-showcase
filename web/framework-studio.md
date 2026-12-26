---
title: Agent Framework Studio
description: Framework contracts, five execution patterns and a verified generated scaffold.
hide: [toc]
---

# Agent Framework Studio

{{ badge: explore }}

Explore framework contracts, compare execution choices, and inspect a verified scaffold.

{{ tabs: view Explore Studio }}

{{ tab: tour Tour }}

## How the frameworks fit

{{ studio_family }}

## Choose a starting point

{{ studio_start }}

## What this demonstrates

{{ studio_demonstrates }}

Follow the [adaptive pattern through the finance replay](page:finance-assistant?tab=adaptive), then explore [Dispatcher under Capabilities](page:framework-studio?view=capabilities&q=Dispatcher).

## Background

Organizations need agentic features that reuse the same controls as the rest of the platform: identity, tenancy, budgets, approvals, idempotency and audit. Ad-hoc scripts and unbounded tool loops do not meet that bar.

- **E2A** — runtime contracts for governed agents, workflows, capabilities, context and budgets.
- **e2a-orchestration** — optional adaptive evidence loop, governed model bridge, retrieval tool and a Dispatcher.
- **Managed providers** — configuration-based model selection behind `BaseLLMAgentService`.
- **P0 / G2C / A2C** — build-time bootstrap and generation of E2A-compatible shells.
- **AI-DLC** — multi-step engineering assistance under the same style of gates, replayed offline here.
- **aidlc-verify** — after the build, the same checks on every pull request, whoever wrote it (a person, `aidlc-change` or a managed coding agent); released in A2C v1.10.0.

## Architecture in text

- **Build-time:** AI-DLC can coordinate P0, G2C and A2C to produce application scaffolds and tests
- **Change:** any pull request (person, aidlc-change, coding agent) → aidlc-verify gate + the tests
- **Runtime:** RequestContext → agents / adaptive evidence → (optional) Dispatcher + BaseWorkflow
- **Controls:** hosts bind policy, identity, budgets and applicable outcome checks

## When to use which pattern

- **LLM-only** — one model call, no tools.
- **Adaptive evidence** — the model may request scoped reads, then propose.
- **Governed workflow** — trusted code authorizes and executes the proposal. Where required, approval is bound to the exact action.

Deterministic and specialist-delegation patterns sit between these. Open [Patterns](page:framework-studio?view=patterns) for all five.

## Current shared framework capabilities

{{ studio_reuse }}

## What this page does not claim

- Not a production load or a joint product matrix.
- Not a generation UI. Build loads a static fixture.
- Not live framework execution.

{{ endtab }}

{{ tab: capabilities Capabilities }}

## Capability catalog

{{ studio_catalog }}

{{ endtab }}

{{ tab: patterns Patterns }}

## Choose an execution pattern

{{ studio_patterns }}

## Compare all five patterns

{{ studio_compare }}

{{ endtab }}

{{ tab: build Build }}

## Build

{{ studio_build }}

{{ endtab }}

{{ endtabs }}

{{ evidence_key }}

{{ studio_snapshot }}
