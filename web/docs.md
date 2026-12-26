---
title: Docs, repos and skills
description: Guides, design documents, repositories and agent skills behind the showcase.
---

# Docs, repos and skills

{{ badge: explore }}

Explore the framework contracts, applications and evidence behind the Showcase.

- **[Agent Framework Studio](page:framework-studio)** · Framework guide. Compare execution patterns, inspect contracts and follow a generated scaffold.
- **[Finance GenAI Assistant](page:finance-assistant?tab=adaptive)** · Recorded replay. Follow evidence gathering, approval and ledger confirmation in the finance example.
- **[Engineering portfolio](https://subhamviky.github.io/subhamviky/)** · Architecture and evidence. Browse the architectural decisions and verification evidence behind the projects.

## Framework documentation

**[Open the E2A Framework Documentation](https://subhamviky.github.io/e2a-docs/)**: quickstarts, guides and the API reference for the whole framework family. The cards below open the design documents.

{{ frameworks }}

## Service repositories

{{ services }}

## Agent skills by audience

Fourteen advisory, read-only skills in the open SKILL.md format.

- **Finance domain.** Check ledger integrity, review adjustments, distinguish duplicates from revisions, and explain payment variances. [Settlement skills](https://github.com/subhamviky/financial-settlement-platform/tree/main/skills) · [Reconciliation skills](https://github.com/subhamviky/payment-reconciliation-engine/tree/main/skills)
- **Core architecture.** Governed agents, replay-safe execution, base-class contracts, configuration, ports and abstraction boundaries. [E2A skills](https://github.com/subhamviky/e2a-framework/tree/main/skills) · [A2C skills](https://github.com/subhamviky/a2c-framework/tree/main/skills)
- **Platform architecture.** Enterprise-to-cloud mapping, non-functional requirements, release gates and evidence. [E2A skills](https://github.com/subhamviky/e2a-framework/tree/main/skills)

The first activation check used one host and model, with two runs per prompt. It loaded the intended skill for all 14 positive prompts. It missed one adversarial prompt, where the assistant refused safely without the skill. The advice itself remains unvalidated.

## Run it yourself

[Run it locally](page:run-locally) has the steps to ask the real assistant code your own questions.
