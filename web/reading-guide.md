---
title: Reading guide
description: Reading paths by role and by time, how the parts divide the work, and every design document.
---

# Reading guide

{{ badge: explore }}

Where to go next, depending on your role and your time. The design documents live in the repositories that own the code; this page gives an order to read them in.

## By role

Three roles, one shared starting point: long-term ownership of a shared charge-calculation platform ([profile](https://github.com/subhamviky/subhamviky#professional-foundation)). Each path follows different evidence.

{{ role_reading }}

[AI-assisted SDLC](page:ai-assisted-sdlc), developer transformation and developer acceleration belong to both architect paths.

## By time and depth

{{ time_reading }}

## How the parts divide the work

{{ layers }}

The model may classify, investigate or explain. Financial posting stays behind deterministic checks, a person's approval and idempotent execution. [See the controls tested](page:guardrails).

## The reasoning behind the design

The architecture journey asks which responsibilities of a well-run enterprise system survive a change of runtime, and which change. Six documents:

- **[Invariants across runtimes](https://github.com/subhamviky/e2a-framework/blob/main/docs/architecture-journey/01-invariants-across-runtimes.md)** What stays the same, what changes, and where the comparison stops.
- **[From deterministic to probabilistic](https://github.com/subhamviky/e2a-framework/blob/main/docs/architecture-journey/02-deterministic-to-probabilistic.md)** What a model-driven consumer changes, and what must stay deterministic.
- **[The journey](https://github.com/subhamviky/e2a-framework/blob/main/docs/architecture-journey/03-journey.md)** How the framework emerged, and what is and is not validated.
- **[Production engineering transferability](https://github.com/subhamviky/e2a-framework/blob/main/docs/architecture-journey/04-production-engineering-transferability.md)** Background jobs, capacity, concurrency and recovery: where each carries over.
- **[Managed-service finance case study](https://github.com/subhamviky/e2a-framework/blob/main/docs/architecture-journey/05-managed-service-composition-case-study.md)** Managed and custom options, with material authority kept in finance.
- **[Abstraction restraint](https://github.com/subhamviky/e2a-framework/blob/main/docs/architecture-journey/06-abstraction-restraint-and-design-tradeoffs.md)** When a shared contract pays for its cost, and when to simplify.

## Where this comes from

An enterprise logistics-finance process, in generic terms, and where each stage shows up in the demonstrations. The mapping shows which principles carry over, not that the applications replicate any platform. Freight execution, for one, is not built here.

{{ journey }}

[Read the architecture journey (6 documents)](https://github.com/subhamviky/e2a-framework/blob/main/docs/architecture-journey/README.md)

## Every component and its documents

"Challenges handled" opens a table of the distributed-system and AI-specific challenges each framework handles, with the class or method and the test behind it.

{{ documents }}

[Every design document in one table, as Markdown and PDF](https://github.com/subhamviky/subhamviky/blob/main/DESIGN_DOCUMENTS.md) · [E2A Framework Documentation](https://subhamviky.github.io/e2a-docs/)
