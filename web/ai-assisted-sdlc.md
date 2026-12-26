---
title: AI-assisted SDLC and A2C
description: How the finance services were scaffolded, how they are changed, and what checks every change.
---

# AI-assisted SDLC and A2C

{{ badge: explore }}

Coding assistants write code quickly. The harder part is keeping its structure, controls and infrastructure right, on the day it is generated and on every change after. A2C handles that part for the services shown here.

[Watch a recorded change](page:finance-assistant?tab=engineering) · [Compose a build request](page:request-builder) · [Inspect a generated scaffold](page:framework-studio?view=build)

## From a request to a repository

One request describes the context, the controls and the task. The AI-DLC pipeline takes it through four stages, then commits the result or undoes it.

{{ aidlc_stages }}

{{ source: aidlc-design }}

## Used to build the finance services

The pipeline generated each service's structure, contracts, Terraform, CI and release gate. The domain logic was completed on those contracts. Each untouched scaffold is kept on its own branch, so the two can be compared. Building the services exposed gaps in A2C, and the fixes went back into it.

{{ built_services }}

Building the order-to-cash, settlement and reconciliation projects together also led to a release of fixes (v1.1.2): no hard-coded author, one service port across the Dockerfile and Terraform, an AWS Lambda entry point, and a GCP instance limit.

{{ source: a2c }}

## Changing a service afterwards

- **A planned change.** `aidlc-change` plans, shows the plan, edits and then verifies, with up to three attempts. If it still fails, nothing is committed. The developer is the author of the commit, and the tool is disclosed in it.
- **Managed coding agents.** A2C writes the project's rules into files such as `AGENTS.md` and `CLAUDE.md`, so an agent working on the service can read them. The files inform; they do not enforce.
- **The gate.** `aidlc-verify` checks every pull request, whoever wrote it. It looks for fewer tests than before, changes to infrastructure or generated records without a maintainer's label, code that does not compile, secrets, and controls that were bypassed.

[Compose one of these commands](page:request-builder?mode=continue)

{{ source: a2c }}

## The gate, tried on three pull requests

On 21 December 2026 the gate was tried on the reconciliation engine:

- [Pull request 39](https://github.com/subhamviky/payment-reconciliation-engine/pull/39) was held until a maintainer labelled it.
- [Pull request 40](https://github.com/subhamviky/payment-reconciliation-engine/pull/40) passed.
- [Pull request 41](https://github.com/subhamviky/payment-reconciliation-engine/pull/41) failed, because it added a dependency.

All five finance services now run the gate.

## A conversation before the change, compared

An optional session lets a developer question the code and refine the requirement before the change runs. It was compared with the plain command on two small tasks, with and without a seeded mistake.

- All 40 changes passed all five checks in both modes.
- The conversation used one more model request per run than the plain command. No time saving was shown.
- The model was an offline replay. Live latency, price and human effort were not measured.

{{ source: aidlc }}

## Limits

- These are independent projects on synthetic data, built and verified by their own CI. They do not show adoption by a team or in production.
- The gate checks its rules and nothing more. A change that passes can still be wrong, so review and the project's own tests stay.
- The gate trial shows the rules working on one repository. It does not measure the quality of any coding agent.

[Design documents for P0, G2C, A2C and the AI-DLC profile](page:reading-guide)
